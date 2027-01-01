# Data profile

Based on two monthly files, received about two months apart (August and October 2026). Figures are rounded, and all examples are invented.

## Summary
- **Each file is a full catalog**, not only new arrivals. About 96% of the rows in the older file are also in the newer one.
- **One row is a title with a quantity**, not one physical copy.
- **There is no ID, ISBN or price.** Books must be matched on text.

## File format
| | |
|---|---|
| Format | Excel (`.xlsx`), not CSV |
| Sheets | `Sheet1` holds the data; `Folha1` is empty |
| Header | Row 1, identical in all 20 files from September 2024 to December 2026, except that the two oldest have no `Data Introd.`. Their seventh column has no name and one stray value |
| Size | About 55,000-57,000 rows, 5 MB |
| Filename | Ends in a `DD-MM-YYYY` date |
| Quirk | The sheet claims about 250 columns, but only the first 7 are used |

## Columns
| Column | Meaning | Empty | Notes |
|---|---|---|---|
| `Autor` | Author | <0.1% | Usually "Surname, First name"; some spelling variants; `???` when unknown |
| `Título` | Title | <0.1% | Nearly all wrapped in double quotes; up to about 580 characters |
| `Editora / Editor` | Publisher | 1% | About 10,000 distinct values |
| `Ano` | Year | 13% | Mixed numbers and text, see below |
| `Temas / Obs.` | Themes and notes | 21% | Several themes separated by `/`; a few are stored as numbers |
| `Qte.` | Quantity | <0.1% | About 82% are 1, highest about 40; a few typos such as `´1` |
| `Data Introd.` | Month added | <0.1% | Portuguese text such as `Set.2024`; about 89% share that one month |

### Year formats
| Shape | Example | Meaning |
|---|---|---|
| Number | `1966` | 82% of rows |
| List | `1974/1976` | Copies from several years |
| Range | `1950-1952` | Probably a multi-volume work |
| Brackets or `?` | `[1950]`, `195?` | Estimated |
| Edition | `3ª Ed.` | Not a year |
| With place | `1950 Porto` | Year and city |

## What changed between the two files
| | Approx. rows |
|---|---|
| Same author, title, publisher and year | 55,000 |
| Only in the older file | 2,200 |
| Only in the newer file | 340 |
| Same book, different quantity | 610 |

- About 280 of the 340 "new" rows look like **edits to existing rows**, mostly to the year.
- The year often changes *because* the quantity does: a second copy turns `1985` into `1981/1985`. **Year is therefore not a safe part of a key.**
- Some of the missing rows are duplicates that were cleaned up, so missing does not always mean sold.
- `Data Introd.` usually stays the same when more copies arrive.

## Data quality issues
- **Rows with no book:** 3 in the older file and about 180 in the newer one have only a quantity and the latest month. They look like arrivals not catalogued yet.
- **Duplicates:** 1-2% of rows share author, title, publisher and year with another row.
- **Key:** author, title, publisher and year, after normalising, is unique for 96-98% of rows.
- Extra spaces, and a few typed-in-the-wrong-cell values in the quantity column.

## Consequences for the design
1. **Raw to bronze** keeps the original Excel file, then converts `Sheet1` and its 7 known columns to Parquet, with every value as text. Later steps never touch Excel.
2. **Silver** only converts values that are already plain: a four-digit year, a whole number, a month. Anything else is left empty. The original year and quantity are kept beside them.
3. **Matching** uses normalised author, title and publisher. Year only helps to separate rows that share those three.
4. **History** tracks quantity per title. A drop suggests a sale and a rise suggests a restock, but neither is certain.
5. **Rows with no book** are counted and set aside, not loaded into the catalog.
6. **Price features** are not possible with this source.

## Working assumptions
The source can't be asked, so these are best guesses from the data. Each one should be easy to change later.

| Question | Assumption | Evidence | If wrong |
|---|---|---|---|
| What are the rows with no book? | Arrivals not catalogued yet. Set aside and counted | They always carry the latest month in the file | The catalog misses a few hundred copies at most |
| Does a missing row mean sold? | Unknown. Call it "no longer listed", never "sold" | Some missing rows are removed duplicates | Nothing breaks, because we make no claim |
| What does `Set.2024` in `Data Introd.` mean? | "September 2024 or earlier" | It is on 99% of the rows in the first catalog with this column | Some books look newer than they are |
| What does a year list mean? | The years found among the copies, not one copy per year | The number of years equals the quantity in about half of these rows; it is lower in 37% and higher in 10% | Year filters may show a title for a year that is gone |
| Is there an ID or price? | No. Titles get an ID generated from author, title and publisher | Neither is in the files | A corrected spelling looks like a new title, unless matching catches it |
