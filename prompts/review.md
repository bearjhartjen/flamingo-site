Review the last commit against the task below. Change no file.
List each problem you find. Name the file and the line.

Write the verdict to {{ .output_file }} as JSON. Use `approve` when no problem blocks the change, and `changes` when one does. For example: `{"verdict":"approve"}`. Create that file before you finish: a review that leaves no output file is a failed review and is run again.

## The task

{{ .item.id }}: {{ .item.title }}

{{ .item.body }}
