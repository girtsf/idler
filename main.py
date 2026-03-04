#!/usr/bin/env python3

import time

import click
import jeepney
from jeepney.io import blocking
from jeepney.wrappers import MessageGenerator
from jeepney.wrappers import new_method_call
from loguru import logger
import psutil


class ScreenSaver(MessageGenerator):
    interface = "org.gnome.ScreenSaver"

    def __init__(
        self, object_path="/org/gnome/ScreenSaver", bus_name="org.gnome.ScreenSaver"
    ):
        super().__init__(object_path=object_path, bus_name=bus_name)

    def Lock(self):
        return new_method_call(self, "Lock")

    def GetActive(self):
        return new_method_call(self, "GetActive")

    def SetActive(self, value):
        return new_method_call(self, "SetActive", "b", (value,))

    def GetActiveTime(self):
        return new_method_call(self, "GetActiveTime")


class Idler:
    def __init__(self, proc_names: list[str]):
        self._server = jeepney.DBusAddress(
            "/org/gnome/ScreenSaver", bus_name="org.gnome.ScreenSaver"
        )
        self._conn = None
        self._proc_names = proc_names

    def _get_screensaver_active_time(self) -> int:
        assert self._conn
        msg = ScreenSaver().GetActiveTime()
        reply = self._conn.send_and_get_reply(msg)
        secs = reply.body[0]
        assert isinstance(secs, int)
        logger.debug(f"screensaver active time: {secs}")
        return secs

    def _kill_processes(self) -> None:
        logger.info("looking for processes to kill")
        for proc in psutil.process_iter(["pid", "name"]):
            name = proc.info["name"]
            if name in self._proc_names:
                logger.info(f"killing {name}")
                proc.kill()
                time.sleep(1)

    def run(self, idle_time_s: int, kill_now: bool) -> None:
        with blocking.open_dbus_connection() as self._conn:
            secs = self._get_screensaver_active_time()
            if secs >= idle_time_s:
                kill_now = True

        if kill_now:
            self._kill_processes()


@click.command
@click.option("--idle-time-s", default=180)
@click.option("--kill-now", is_flag=True)
@click.argument("proc-names", nargs=-1)
def main(*, idle_time_s: int, kill_now: bool, proc_names: list[str]):
    Idler(proc_names).run(idle_time_s, kill_now)


if __name__ == "__main__":
    main()
