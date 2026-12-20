# Stage 18 pre-acceptance attempt v1

The first directed suite run failed before evidence generation because the bounded-audit assertion treated the substring `one` inside the fixed component name `MediumTransaction` as leaked payload. The assertion was corrected to check the exact reason and absence of payload/object field names. This directory is not acceptance evidence.
