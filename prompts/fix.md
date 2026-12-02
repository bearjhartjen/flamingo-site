This is an automated beehest step, not an interactive session. Do not run the spend-guard startup check, do not read memory, and do not ask questions. Fix the findings now.

Fix each problem in the findings below. Run the checks of the project.

The engine commits for you; do not run git commit. Before you finish, write your commit message to {{ .output_file }} with a command like:

    printf '%s' '{"commit_subject":"one line","commit_body":"plain sentences"}' > {{ .output_file }}

A step that leaves no output file fails and runs again.

## The task

{{ .item.id }}: {{ .item.title }}

{{ .item.body }}

## The findings

{{ .findings }}
