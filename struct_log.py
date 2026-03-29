#!/usr/bin/env python3
"""struct_log - Structured logger with JSON output, levels, and context."""
import sys, json, time

LEVELS = {"debug": 10, "info": 20, "warn": 30, "error": 40, "fatal": 50}

class Logger:
    def __init__(self, name="", level="info", output=None):
        self.name = name
        self.level = LEVELS.get(level, 20)
        self.output = output if output is not None else []
        self.context = {}
    def with_context(self, **kwargs):
        l = Logger(self.name, level="debug", output=self.output)
        l.level = self.level
        l.context = {**self.context, **kwargs}
        return l
    def _log(self, level, msg, **kwargs):
        if LEVELS[level] < self.level: return
        entry = {"ts": time.time(), "level": level, "msg": msg, **self.context, **kwargs}
        if self.name: entry["logger"] = self.name
        self.output.append(entry)
    def debug(self, msg, **kw): self._log("debug", msg, **kw)
    def info(self, msg, **kw): self._log("info", msg, **kw)
    def warn(self, msg, **kw): self._log("warn", msg, **kw)
    def error(self, msg, **kw): self._log("error", msg, **kw)
    def fatal(self, msg, **kw): self._log("fatal", msg, **kw)

def test():
    buf = []
    log = Logger("app", level="info", output=buf)
    log.debug("hidden")
    log.info("started", port=8080)
    log.error("fail", code=500)
    assert len(buf) == 2
    assert buf[0]["msg"] == "started" and buf[0]["port"] == 8080
    assert buf[1]["level"] == "error"
    child = log.with_context(request_id="abc")
    child.info("handling")
    assert buf[2]["request_id"] == "abc"
    print("struct_log: all tests passed")

if __name__ == "__main__":
    test() if "--test" in sys.argv else print("Usage: struct_log.py --test")
