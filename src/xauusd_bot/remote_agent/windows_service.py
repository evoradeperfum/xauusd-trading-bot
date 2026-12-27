"""Windows service integration (pywin32, optional, Windows only).

Not installed automatically. See remote-agent/scripts/ for install/remove.
Runs as a standard service account; no admin rights needed at runtime.
"""
from __future__ import annotations

SERVICE_NAME = "XAUUSDBotRemoteAgent"
SERVICE_DISPLAY_NAME = "XAUUSD Bot Remote Agent"


def run_as_service() -> None:  # pragma: no cover - Windows only
    try:
        import servicemanager
        import win32event
        import win32service
        import win32serviceutil
    except ImportError as exc:
        raise RuntimeError(
            "pywin32 is required for Windows service mode; "
            "install requirements-agent.txt on Windows"
        ) from exc

    from xauusd_bot.remote_agent.__main__ import build_agent

    class AgentService(win32serviceutil.ServiceFramework):
        _svc_name_ = SERVICE_NAME
        _svc_display_name_ = SERVICE_DISPLAY_NAME

        def __init__(self, args):
            super().__init__(args)
            self._stop_event = win32event.CreateEvent(None, 0, 0, None)
            self._agent = None

        def SvcStop(self):
            self.ReportServiceStatus(win32service.SERVICE_STOP_PENDING)
            if self._agent is not None:
                self._agent.request_stop()
            win32event.SetEvent(self._stop_event)

        def SvcDoRun(self):
            servicemanager.LogMsg(
                servicemanager.EVENTLOG_INFORMATION_TYPE,
                servicemanager.PYS_SERVICE_STARTED, (self._svc_name_, ""))
            self._agent = build_agent()
            self._agent.run()

    win32serviceutil.HandleCommandLine(AgentService)
