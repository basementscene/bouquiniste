{# Lower case, without accents or punctuation #}
{% macro simplify(column) -%}
    trim(regexp_replace(regexp_replace(normalize(lower(ifnull({{ column }}, '')), nfd), r'\pM', ''), r'[^\pL\pN]+', ' '))
{%- endmacro %}

{# The files have no ID, so the same author, title and publisher always give the same one #}
{% macro title_id() -%}
    to_hex(md5(concat(
        {{ simplify('author') }}, '|',
        {{ simplify('title') }}, '|',
        {{ simplify('publisher') }}
    )))
{%- endmacro %}
