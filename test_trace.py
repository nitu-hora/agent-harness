from trace import setup, new_run_id, log_step, print_trace

setup()
run_id = new_run_id()
log_step(run_id, 1, "", "add", '{"a": 5, "b": 7}', "12", 850, 287)
log_step(run_id, 2, "", "add", '{"a": 12, "b": 3}', "15", 790, 326)
log_step(run_id, 3, "", None, None, "The answer is 15.", 640, 364)
print_trace(run_id)