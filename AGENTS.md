# AGENTS.md

## Coding Rules

1. Do not use MATLAB line-continuation ellipses (`...`) in MATLAB code.

2. For your operation such as running a batch command, use the UNC path for network Volume X, Y, Z. For example, `Y:\codex_projects\`-> `\\Oasis\creek\codex_projects`. However, for writing the codes, do not use UNC path

3. You cannot modify existing data files outside the codex projects directory "\\Oasis\creek\codex_projects". This includes files with extensions such as `.mat`, `.csv`, and `.xlsx`. However, when you edit or write a code, it's output can exist outside the codex project directory.

4. It is allowed to create new files when needed, but existing data files outside `\\Oasis\creek\codex_projects` must not be overwritten, edited, moved, or deleted.

5. Save and retrieve data "excels, mat files"from your experiments in "\\Oasis\creek\codex_projects\codex_experiments\"

6. Save your new code in current directory.
