-- The end date is exclusive
WITH spine AS (
    {{ dbt_utils.date_spine(
        datepart="day",
        start_date="cast('2020-01-01' as date)",
        end_date="cast('2030-01-01' as date)"
    ) }}
)

select
    to_number(to_char(date_day, 'YYYYMMDD')) AS date_key,
    extract(year       from date_day)               as year,
    extract(quarter    from date_day)               as quarter,
    extract(month      from date_day)               as month,
    extract(day        from date_day)               as day_of_month,
    extract(week       from date_day)               as week_of_year,
    dayofweekiso(date_day)                          as day_of_week,
    extract(dayofyear  from date_day)               as day_of_year,

    -- Flags
    dayofweekiso(date_day) in (6, 7) AS is_weekend,
    DAYOFWEEKISO(date_day) between 1 and 5 as is_weekday,
    case when extract(day from date_day) = 1
         then true else false end as is_month_start,
    case
    when CAST(date_day as date) = last_day(date_day)
    then TRUE else FALSE
end as is_month_end

from spine   