--record.info.sql
with filtered_data as (
    select
	  playtime,
	  case when guest = 0 then player_name else player_name || '(*)' end as player_name, -- ゲスト無効
	  seat,
	  cond,
	  grp,
	  ok
    from record_data
    where mode = :mode and seat <= :mode
    and rule_version in (<<rule_list>>)
    and playtime between :starttime and :endtime
    --[separate] and source = :source
    --[individual] --[guest_not_skip] and guest_count <= 1
    --[individual] --[guest_skip] and guest = 0
    --[individual] --[player_name] and player_name in (<<player_list>>)
    --[team] and team_name != '未所属'
    --[team] --[friendly_fire] and same_team != 0
    --[team] --[player_name] and team_name in (<<player_list>>)
    --[search_word] and comment like :search_word
),
max_streaks as (
    select player_name, seat, cond, max(cnt) as max_streak
    from (
        select player_name, seat, cond, grp, count(*) as cnt
        from filtered_data
        where ok = 1
        group by player_name, seat, cond, grp
    )
    group by player_name, seat, cond
),
current_streaks as (
    select
        f.player_name, f.seat, f.cond,
        case when latest_ok = 0 then 0 else count(*) end as cur_streak
    from filtered_data f
    join (
        select player_name, seat, cond, grp, ok as latest_ok
        from (
            select *, row_number() over (partition by player_name, seat, cond order by playtime desc) as rn
            from filtered_data
        )
        where rn = 1
    ) latest
        on f.player_name = latest.player_name
        and f.seat = latest.seat
        and f.cond = latest.cond
        and f.grp = latest.grp
    where f.ok = 1
    group by f.player_name, f.seat, f.cond, latest_ok
)
select
    m.player_name as name,
    case
        when m.seat = 1 then '東家'
        when m.seat = 2 then '南家'
        when m.seat = 3 then '西家'
        when m.seat = 4 then '北家'
        else '全体'
    end as seat,
    m.seat as id,
    ifnull(max(case when m.cond = 'top1' then m.max_streak end), 0) as top1_max,
    ifnull(max(case when c.cond = 'top1' then c.cur_streak end), 0) as top1_cur,
    ifnull(max(case when m.cond = 'top2' then m.max_streak end), 0) as top2_max,
    ifnull(max(case when c.cond = 'top2' then c.cur_streak end), 0) as top2_cur,
    ifnull(max(case when m.cond = 'top3' then m.max_streak end), 0) as top3_max,
    ifnull(max(case when c.cond = 'top3' then c.cur_streak end), 0) as top3_cur,
    ifnull(max(case when m.cond = 'lose2' then m.max_streak end), 0) as lose2_max,
    ifnull(max(case when c.cond = 'lose2' then c.cur_streak end), 0) as lose2_cur,
    ifnull(max(case when m.cond = 'lose3' then m.max_streak end), 0) as lose3_max,
    ifnull(max(case when c.cond = 'lose3' then c.cur_streak end), 0) as lose3_cur,
    ifnull(max(case when m.cond = 'lose4' then m.max_streak end), 0) as lose4_max,
    ifnull(max(case when c.cond = 'lose4' then c.cur_streak end), 0) as lose4_cur
from max_streaks m
left join current_streaks c
    on m.player_name = c.player_name
    and m.seat = c.seat
    and m.cond = c.cond
group by m.player_name, m.seat
;
