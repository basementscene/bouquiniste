{# Turns text like Set.2024 into the first day of that month #}
{% macro month_to_date(column) -%}
    date(
        safe_cast(split({{ column }}, '.')[safe_offset(1)] as int64),
        case lower(split({{ column }}, '.')[safe_offset(0)])
            when 'jan' then 1
            when 'fev' then 2
            when 'mar' then 3
            when 'abr' then 4
            when 'mai' then 5
            when 'jun' then 6
            when 'jul' then 7
            when 'ago' then 8
            when 'set' then 9
            when 'out' then 10
            when 'nov' then 11
            when 'dez' then 12
        end,
        1
    )
{%- endmacro %}
