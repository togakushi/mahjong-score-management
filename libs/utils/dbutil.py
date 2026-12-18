"""
libs/utils/dbutil.py
"""

import logging
import sqlite3
from contextlib import closing
from importlib.resources import files
from typing import TYPE_CHECKING, Any, Optional, Union

import libs.global_value as g
from libs.types import QueryMap

if TYPE_CHECKING:
    from pathlib import Path


def connection(database_path: Union["Path", str]) -> sqlite3.Connection:
    """
    DB接続共通処理

    Args:
        database_path (Union[Path, str]): データベースファイル

    Returns:
        sqlite3.Connection: オブジェクト

    """
    conn = sqlite3.connect(
        database=f"file:{database_path}",
        # detect_types=sqlite3.PARSE_DECLTYPES,
        uri=True,
    )
    conn.row_factory = sqlite3.Row

    return conn


def execute(query: str, params: Optional[dict[str, Any]] = None) -> list[dict[str, Any]]:
    """
    クエリ実行

    Args:
        query (str): 実行クエリ
        params (dict[str,Any], optional): プレースホルダ

    Returns:
        list[dict[str, Any]]: 実行結果

    """
    if not params:
        params = g.params.placeholder()

    ret: list[dict[str, Any]] = []

    g.params.update_from_dict(params)
    query = g.params.query_modification(query)

    if g.args.verbose & 0x01:
        print(f">>> params={g.params.placeholder()}")
        print(f">>> SQL -> {g.cfg.setting.database_file}\n{g.params.named_query(query)}")

    with closing(connection(g.cfg.setting.database_file)) as conn:
        try:
            rows = conn.execute(query, params)
            if conn.total_changes:
                conn.commit()
        except sqlite3.OperationalError as err:
            logging.error("OperationalError: %s", err)
            logging.error("params=%s", g.params.placeholder())
            logging.error("query: %s", g.params.named_query(query))
            return ret

        for row in rows.fetchall():
            ret.append(dict(row))

        if g.args.verbose & 0x02:
            print("=" * 80)
            print(ret)

    return ret


def query(keyword: QueryMap.QueryType) -> str:
    """
    SQLクエリを返す

    Args:
        keyword (QueryMap.QueryType): SQL選択キーワード

    Raises:
        ValueError: 未定義のキーワード

    Returns:
        str: SQL文

    """
    with open(str(files("files.queries").joinpath(str(keyword))), "r", encoding="utf-8") as queryfile:
        return queryfile.read().replace("<time_adjust>", str(g.cfg.setting.time_adjust)).strip()


def table_info(conn: sqlite3.Connection, table_name: str) -> dict[str, Any]:
    """
    テーブルのスキーマを取得して辞書で返す

    Args:
        conn (sqlite3.Connection): オブジェクト
        table_name (str): テーブル名

    Returns:
        dict[str, Any]: スキーマ

    """
    rows = conn.execute(f"pragma table_info('{table_name}');")
    schema = {row["name"]: dict(row) for row in rows.fetchall()}

    return schema
