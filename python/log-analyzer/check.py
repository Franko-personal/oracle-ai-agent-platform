from log_analyzer import parse_line

print(parse_line("2027-01-04T08:00:02 INFO POST /ask 200 1759ms"))
print(parse_line("hello"))