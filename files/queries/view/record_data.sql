create view if not exists record_data as
with seat_data as (
    select
        datetime(playtime) as playtime,
        p1_name as player_name,
        1 as seat,
        case when p1_name not in (select name from member where id != 0) then 1 else 0 end as guest,
        p1_rank as rank,
        mode,
        rule_version,
        comment,
        source,
        t.name as team_name,
        sum(case when p1_name not in (select name from member where id != 0) then 1 else 0 end) over (partition by playtime) as guest_count,
        count(*) over (partition by playtime, t.name) as same_team
    from result r
    left join member m on m.name = r.p1_name
    left join team t on t.id = m.team_id
    union all select
        datetime(playtime), p2_name, 2, case when p2_name not in (select name from member where id != 0) then 1 else 0 end,
        p2_rank, mode, rule_version, comment, source, t.name,
        sum(case when p2_name not in (select name from member where id != 0) then 1 else 0 end) over (partition by playtime),
        count(*) over (partition by playtime, t.name)
    from result r
    left join member m on m.name = r.p2_name
    left join team t on t.id = m.team_id
    union all select
        datetime(playtime), p3_name, 3, case when p3_name not in (select name from member where id != 0) then 1 else 0 end,
        p3_rank, mode, rule_version, comment, source, t.name,
        sum(case when p3_name not in (select name from member where id != 0) then 1 else 0 end) over (partition by playtime),
        count(*) over (partition by playtime, t.name)
    from result r
    left join member m on m.name = r.p3_name
    left join team t on t.id = m.team_id
    union all select
        datetime(playtime), p4_name, 4, case when p4_name not in (select name from member where id != 0) then 1 else 0 end,
        p4_rank, mode, rule_version, comment, source, t.name,
        sum(case when p4_name not in (select name from member where id != 0) then 1 else 0 end) over (partition by playtime),
        count(*) over (partition by playtime, t.name)
    from result r
    left join member m on m.name = r.p4_name
    left join team t on t.id = m.team_id
),
base_tbl as (
    select playtime, player_name, team_name, seat, guest, rank, mode, rule_version, comment, source, guest_count, same_team from seat_data
    union all
    select playtime, player_name, team_name, 0 as seat, guest, rank, mode, rule_version, comment, source, guest_count, same_team from seat_data
)
select
    playtime, seat, rank, guest, mode, rule_version, comment, source, guest_count, same_team, player_name, team_name,
    'top1' as cond, rank = 1 as ok,
    sum(case when rank = 1 then 0 else 1 end) over (partition by player_name, seat, 'top1' order by playtime) as grp
from base_tbl
union all select
    playtime, seat, rank, guest, mode, rule_version, comment, source, guest_count, same_team, player_name, team_name,
    'top2', rank <= 2,
    sum(case when rank <= 2 then 0 else 1 end) over (partition by player_name, seat, 'top2' order by playtime)
from base_tbl
union all select
    playtime, seat, rank, guest, mode, rule_version, comment, source, guest_count, same_team, player_name, team_name,
    'top3', rank <= 3,
    sum(case when rank <= 3 then 0 else 1 end) over (partition by player_name, seat, 'top3' order by playtime)
from base_tbl
union all select
    playtime, seat, rank, guest, mode, rule_version, comment, source, guest_count, same_team, player_name, team_name,
    'lose2', rank >= 2,
    sum(case when rank >= 2 then 0 else 1 end) over (partition by player_name, seat, 'lose2' order by playtime)
from base_tbl
union all select
    playtime, seat, rank, guest, mode, rule_version, comment, source, guest_count, same_team, player_name, team_name,
    'lose3', rank >= 3,
    sum(case when rank >= 3 then 0 else 1 end) over (partition by player_name, seat, 'lose3' order by playtime)
from base_tbl
union all select
    playtime, seat, rank, guest, mode, rule_version, comment, source, guest_count, same_team, player_name, team_name,
    'lose4', rank = 4,
    sum(case when rank = 4 then 0 else 1 end) over (partition by player_name, seat, 'lose4' order by playtime)
from base_tbl
;
