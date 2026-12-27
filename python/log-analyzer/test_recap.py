from recap import parse_line,percentile
def test_parse_valid_line():
    outcome={"hour":"08",
             "level":"INFO",
             "method":"GET",
             "path":"/health",
             "status":"200",
             "duration":10
        }
    assert parse_line("2027-01-04T08:00:50 INFO GET /health 200 10ms")==outcome
def test_parse_line_garbage_returns_none():
    assert parse_line("Boom") is None

def test_parse_line_invalid_duration_returns_none():
    assert parse_line("2027-01-04T08:00:50 INFO GET /health 200 abcms") is None

def test_percentile_p50():
    assert percentile([1,3,5,6,2,4,7,9,8,10],50) == 5

def test_percentile_p100_is_max():
    assert percentile([1,3,5,6,2,4,7,9,10,8],100) == 10

def test_percentile_list_keeps_order():
    my_list=[1,8,5,3]
    assert percentile(my_list,50) == 3
    assert my_list == [1,8,5,3]
