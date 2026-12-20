# kit-data Specification

## Purpose
TBD - created by archiving change add-banned-books-kit. Update Purpose after archive.
## Requirements
### Requirement: One data file for all printed book facts
The kit SHALL read every printed book fact from `data/books.toml`: works (band title, band byline, challenge reasons, ban rows) and volumes (work reference, call number top and bottom, accession year, card author, card title, pocket author, pocket title, quotes with attribution, typewriter seed, optional ban-row override, optional ISBN). No generator SHALL hard-code a book fact.

#### Scenario: Edit a ban row once
- **WHEN** a ban row of a work is changed in `data/books.toml` and an edition is rebuilt
- **THEN** the card of every volume of that work shows the new row, and no other file needs editing

#### Scenario: Volume override
- **WHEN** a volume defines its own ban rows
- **THEN** its card uses those rows instead of its work's rows

### Requirement: Ban rows carry provenance
Each ban row SHALL have `when` and `where` (the printed text) and MAY have `source` (a URL or a citation) and `checked` (boolean, default false: true when an independent source confirmed the row, not only an AI-generated list). Only `when` and `where` SHALL be printed.

#### Scenario: Source not printed
- **WHEN** a row has a `source`
- **THEN** the source text does not appear in any generated HTML or PDF

### Requirement: Data validation
Loading the data SHALL fail with a message naming the entry and field when a required field is missing, a volume references an unknown work, two volumes share an id, or two volumes share an accession number.

#### Scenario: Unknown work
- **WHEN** a volume's `work` names no defined work
- **THEN** the build stops before writing any file and the message names the volume and the missing work

