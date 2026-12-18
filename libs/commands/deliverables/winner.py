"""
月間上位
"""

from typing import TYPE_CHECKING, Any, cast

import matplotlib.pyplot as plt
import pandas as pd

import libs.global_value as g
from libs.domain.datamodels import GameInfo
from libs.functions import message
from libs.types import QueryMap, StyleOptions
from libs.utils import graphutil, textutil

if TYPE_CHECKING:
    from integrations.protocols import MessageParserProtocol


def plot(m: "MessageParserProtocol") -> None:
    """
    成績上位者を一覧化

    Args:
        m (MessageParserProtocol): メッセージデータ

    """
    # パラメータ更新
    m.status.command_type = m.COMMAND_TYPE.RECORD_SUMMARY

    # データ取得
    title: str = "成績上位者"
    game_info = GameInfo()
    results_df = g.params.read_data(QueryMap.Report.WINNER)
    m.set_headline(message.header(game_info, m), StyleOptions(title=title))

    if len(results_df) == 0:
        m.status.result = False
        return

    # 匿名化
    if g.params.anonymous:
        name_list: list[Any] = []
        for col in [f"name{x}" for x in range(1, 6)]:
            name_list.extend(results_df[col].unique().tolist())
        mapping_dict = textutil.anonymous_mapping(list(set(name_list)))
        for col in [f"name{x}" for x in range(1, 6)]:
            results_df[col] = results_df[col].replace(mapping_dict)

    # 集計
    results: dict[str, Any] = {}
    for v in results_df.itertuples(index=False):
        collection = cast(str, v.collection)
        results[collection] = {}
        results[collection]["集計月"] = collection
        for x in range(1, 6):
            point_col = f"point{x}"
            point_val = getattr(v, point_col)
            if pd.isna(point_val):
                results[collection][f"{x}位"] = "該当者なし"
            else:
                results[collection][f"{x}位"] = "{} ({}pt)".format(
                    getattr(v, f"name{x}"),
                    str("{:+}".format(point_val)).replace("-", "▲"),
                )

    # グラフ設定
    match g.adapter.conf.plotting_backend:
        case "plotly":
            report_file_path = textutil.save_file_path("report.html")
        case _:
            graphutil.setup()
            report_file_path = textutil.save_file_path("report.png")
            plt.rcParams["font.size"] = 6

            # 色彩設定
            match (plt.rcParams["text.color"], plt.rcParams["figure.facecolor"]):
                case text_color, bg_color if text_color == "black" and bg_color == "white":
                    line_color1 = "#ffffff"
                    line_color2 = "#dddddd"
                case text_color, bg_color if text_color == "white" and bg_color == "black":
                    line_color1 = "#000000"
                    line_color2 = "#111111"
                case _:
                    line_color1 = plt.rcParams["figure.facecolor"]
                    line_color2 = plt.rcParams["figure.facecolor"]

            column_labels = list(results[list(results.keys())[0]].keys())
            column_color = ["#000080" for i in column_labels]

            cell_param = []
            cell_color = []
            line_count = 0
            for _, val in results.items():
                line_count += 1
                cell_param.append([val[y] for y in column_labels])
                if line_count % 2:
                    cell_color.append([line_color1 for i in column_labels])
                else:
                    cell_color.append([line_color2 for i in column_labels])

            fig = plt.figure(figsize=(6.5, (len(results) * 0.2) + 0.8), dpi=200, tight_layout=True)
            ax_dummy = fig.add_subplot(111)
            ax_dummy.axis("off")

            plt.title("成績上位者", fontsize=12)

            tb = plt.table(
                colLabels=column_labels,
                colColours=column_color,
                cellText=cell_param,
                cellColours=cell_color,
                loc="center",
            )

            tb.auto_set_font_size(False)
            for i in range(len(column_labels)):
                tb[0, i].set_text_props(color="#FFFFFF", weight="bold")
            for i in range(len(results.keys()) + 1):
                for j in range(len(column_labels)):
                    tb[i, j].set_text_props(ha="center")

            # 追加テキスト
            remark_text = "".join(message.remarks(True)) + message.search_word(True)
            add_text = "{} {}".format(
                f"[検索範囲：{game_info.search_range}]",
                f"[{remark_text}]" if remark_text else "",
            )

            fig.text(
                0.01,
                0.02,  # 表示位置(左下0,0 右下0,1)
                add_text,
                transform=fig.transFigure,
                fontsize=6,
            )

            fig.savefig(report_file_path)

    match g.adapter.interface_type:
        case "slack" | "discord":
            m.set_message(report_file_path, StyleOptions(title=title, use_comment=True, header_hidden=True))
        case "web":
            m.set_message(results_df, StyleOptions(title=title))
        case _:
            m.set_message(pd.DataFrame(results).T, StyleOptions(title=title))
