{# Single spaces, none at the ends, and empty instead of blank #}
{% macro clean_text(column) -%}
    nullif(trim(regexp_replace({{ column }}, r'[\s\pZ]+', ' ')), '')
{%- endmacro %}
