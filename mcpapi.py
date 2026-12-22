import os
from typing import Any

import requests


class IOSMCP:
    def __init__(
        self,
        base_url: str | None = None,
        timeout: float = 30.0,
        session_id: str | None = None,
        auto_initialize: bool = False,
    ) -> None:
        self.base_url = (
            base_url or os.getenv("IOS_MCP_URL", "http://192.168.1.253:8090")
        ).rstrip("/")
        self.timeout = timeout
        self.session_id = session_id
        self._http = requests.Session()
        self._request_id = 0

        if auto_initialize and not self.session_id:
            self.initialize()

    def _headers(self, extra: dict[str, str] | None = None) -> dict[str, str]:
        headers = dict(extra or {})
        if self.session_id:
            headers["Mcp-Session-Id"] = self.session_id
        return headers

    def _post_rpc(self, method: str, params: dict[str, Any] | None = None) -> Any:
        self._request_id += 1
        response = self._http.post(
            f"{self.base_url}/mcp",
            headers=self._headers({"Content-Type": "application/json"}),
            json={
                "jsonrpc": "2.0",
                "id": self._request_id,
                "method": method,
                "params": params if params is not None else {},
            },
            timeout=self.timeout,
        )
        response.raise_for_status()

        sid = response.headers.get("Mcp-Session-Id")
        if sid:
            self.session_id = sid

        payload = response.json()
        if "error" in payload:
            raise RuntimeError(f"MCP request failed ({method}): {payload['error']}")

        return payload.get("result")

    def initialize(
        self,
        protocol_version: str = "2025-11-25",
        client_name: str = "ios-mcp-python-client",
        client_version: str = "1.0.0",
    ) -> Any:
        return self._post_rpc(
            "initialize",
            {
                "protocolVersion": protocol_version,
                "capabilities": {},
                "clientInfo": {
                    "name": client_name,
                    "version": client_version,
                },
            },
        )

    def call_tool(
        self, name: str, arguments: dict[str, Any] | None = None
    ) -> Any:
        result = self._post_rpc(
            "tools/call",
            {
                "name": name,
                "arguments": arguments or {},
            },
        )
        if isinstance(result, dict) and result.get("isError"):
            raise RuntimeError(f"Tool {name!r} failed: {result.get('content')}")
        return result

    def list_tools(self) -> Any:
        return self._post_rpc("tools/list", {})

    def health(self) -> Any:
        response = self._http.get(
            f"{self.base_url}/health",
            headers=self._headers(),
            timeout=self.timeout,
        )
        response.raise_for_status()
        return response.json()

    def upload_file(self, path: str) -> Any:
        with open(path, "rb") as file:
            response = self._http.post(
                f"{self.base_url}/upload_file",
                data=file,
                headers=self._headers({"X-Filename": os.path.basename(path)}),
                timeout=self.timeout,
            )
        response.raise_for_status()
        return response.json()

    def download_file(
        self, remote_path: str, local_path: str | None = None
    ) -> bytes | str:
        response = self._http.get(
            f"{self.base_url}/download_file",
            params={"path": remote_path},
            headers=self._headers(),
            stream=True,
            timeout=self.timeout,
        )
        response.raise_for_status()
        if local_path:
            parent = os.path.dirname(os.path.abspath(local_path))
            if parent:
                os.makedirs(parent, exist_ok=True)
            with open(local_path, "wb") as out:
                for chunk in response.iter_content(chunk_size=65536):
                    if chunk:
                        out.write(chunk)
            return local_path
        return response.content

    # ==================== 1. 硬件按键 ====================

    def press_volume_up(self, duration: float | None = None) -> Any:
        args: dict[str, Any] = {}
        if duration is not None:
            args["duration"] = duration
        return self.call_tool("press_volume_up", args)

    def press_volume_down(self, duration: float | None = None) -> Any:
        args: dict[str, Any] = {}
        if duration is not None:
            args["duration"] = duration
        return self.call_tool("press_volume_down", args)

    def press_power(self, duration: float | None = None) -> Any:
        args: dict[str, Any] = {}
        if duration is not None:
            args["duration"] = duration
        return self.call_tool("press_power", args)

    def press_home(self, duration: float | None = None) -> Any:
        args: dict[str, Any] = {}
        if duration is not None:
            args["duration"] = duration
        return self.call_tool("press_home", args)

    def wake_and_home(
        self,
        sequence: str | None = None,
        duration: float | None = None,
        delay_ms: float | None = None,
    ) -> Any:
        args: dict[str, Any] = {}
        if sequence is not None:
            args["sequence"] = sequence
        if duration is not None:
            args["duration"] = duration
        if delay_ms is not None:
            args["delay_ms"] = delay_ms
        return self.call_tool("wake_and_home", args)

    def toggle_mute(self, duration: float | None = None) -> Any:
        args: dict[str, Any] = {}
        if duration is not None:
            args["duration"] = duration
        return self.call_tool("toggle_mute", args)

    # ==================== 2. 触控手势 ====================

    def tap_screen(self, x: float, y: float, radius: float, duration: float) -> Any:
        return self.call_tool("tap_screen", {"x": x, "y": y, "radius": radius, "duration": duration})

    def tap_element(
        self,
        text: str | None = None,
        identifier: str | None = None,
        match: str | None = None,
        role: str | None = None,
        index: int | None = None,
    ) -> Any:
        args: dict[str, Any] = {}
        if text is not None:
            args["text"] = text
        if identifier is not None:
            args["identifier"] = identifier
        if match is not None:
            args["match"] = match
        if role is not None:
            args["role"] = role
        if index is not None:
            args["index"] = index
        return self.call_tool("tap_element", args)

    def swipe_screen(
        self,
        from_x: float,
        from_y: float,
        to_x: float,
        to_y: float,
        duration: float | None = None,
        steps: int | None = None,
    ) -> Any:
        args: dict[str, Any] = {
            "fromX": from_x,
            "fromY": from_y,
            "toX": to_x,
            "toY": to_y,
        }
        if duration is not None:
            args["duration"] = duration
        if steps is not None:
            args["steps"] = steps
        return self.call_tool("swipe_screen", args)

    def long_press(
        self, x: float, y: float, duration: float | None = None
    ) -> Any:
        args: dict[str, Any] = {"x": x, "y": y}
        if duration is not None:
            args["duration"] = duration
        return self.call_tool("long_press", args)

    def double_tap(
        self, x: float, y: float, interval: float | None = None
    ) -> Any:
        args: dict[str, Any] = {"x": x, "y": y}
        if interval is not None:
            args["interval"] = interval
        return self.call_tool("double_tap", args)

    def drag_and_drop(
        self,
        from_x: float | None = None,
        from_y: float | None = None,
        to_x: float | None = None,
        to_y: float | None = None,
        points: list[dict[str, float]] | None = None,
        hold_duration: float | None = None,
        move_duration: float | None = None,
        steps: int | None = None,
    ) -> Any:
        args: dict[str, Any] = {}
        if points is not None:
            args["points"] = points
        if from_x is not None:
            args["fromX"] = from_x
        if from_y is not None:
            args["fromY"] = from_y
        if to_x is not None:
            args["toX"] = to_x
        if to_y is not None:
            args["toY"] = to_y
        if hold_duration is not None:
            args["hold_duration"] = hold_duration
        if move_duration is not None:
            args["move_duration"] = move_duration
        if steps is not None:
            args["steps"] = steps
        return self.call_tool("drag_and_drop", args)

    # ==================== 3. 文字输入 ====================

    def input_text(self, text: str) -> Any:
        return self.call_tool("input_text", {"text": text})

    def type_text(self, text: str, delay_ms: float | None = None) -> Any:
        args: dict[str, Any] = {"text": text}
        if delay_ms is not None:
            args["delay_ms"] = delay_ms
        return self.call_tool("type_text", args)

    def press_key(self, key: str) -> Any:
        return self.call_tool("press_key", {"key": key})

    # ==================== 4. 屏幕与无障碍 / OCR ====================

    def get_screen_info(self) -> Any:
        return self.call_tool("get_screen_info", {})

    def screenshot(self, debug: bool | None = None) -> Any:
        args: dict[str, Any] = {}
        if debug is not None:
            args["debug"] = debug
        return self.call_tool("screenshot", args)

    def screenshotEx(self, debug: bool | None = None) -> Any:
        args: dict[str, Any] = {}
        if debug is not None:
            args["debug"] = debug
        return self.call_tool("screenshotEx", args)

    def get_ui_elements(
        self,
        clickable_only: bool | None = None,
        visible_only: bool | None = None,
        limit: int | None = None,
        max_elements: int | None = None,
        debug: bool | None = None,
    ) -> Any:
        args: dict[str, Any] = {}
        if clickable_only is not None:
            args["clickable_only"] = clickable_only
        if visible_only is not None:
            args["visible_only"] = visible_only
        if limit is not None:
            args["limit"] = limit
        if max_elements is not None:
            args["max_elements"] = max_elements
        if debug is not None:
            args["debug"] = debug
        return self.call_tool("get_ui_elements", args)

    def get_element_at_point(
        self, x: float, y: float, debug: bool | None = None
    ) -> Any:
        args: dict[str, Any] = {"x": x, "y": y}
        if debug is not None:
            args["debug"] = debug
        return self.call_tool("get_element_at_point", args)

    def wait_for_element(
        self,
        text: str | None = None,
        identifier: str | None = None,
        match: str | None = None,
        role: str | None = None,
        timeout_ms: float | None = None,
        interval_ms: float | None = None,
    ) -> Any:
        args: dict[str, Any] = {}
        if text is not None:
            args["text"] = text
        if identifier is not None:
            args["identifier"] = identifier
        if match is not None:
            args["match"] = match
        if role is not None:
            args["role"] = role
        if timeout_ms is not None:
            args["timeout_ms"] = timeout_ms
        if interval_ms is not None:
            args["interval_ms"] = interval_ms
        return self.call_tool("wait_for_element", args)

    def wait_for_disappear(
        self,
        text: str | None = None,
        identifier: str | None = None,
        match: str | None = None,
        role: str | None = None,
        timeout_ms: float | None = None,
        interval_ms: float | None = None,
    ) -> Any:
        args: dict[str, Any] = {}
        if text is not None:
            args["text"] = text
        if identifier is not None:
            args["identifier"] = identifier
        if match is not None:
            args["match"] = match
        if role is not None:
            args["role"] = role
        if timeout_ms is not None:
            args["timeout_ms"] = timeout_ms
        if interval_ms is not None:
            args["interval_ms"] = interval_ms
        return self.call_tool("wait_for_disappear", args)

    def ocr_screen(
        self,
        engine: str | None = None,
        min_confidence: float | None = None,
        region: dict[str, float] | None = None,
        languages: list[str] | None = None,
        fast: bool | None = None,
    ) -> Any:
        args: dict[str, Any] = {}
        if engine is not None:
            args["engine"] = engine
        if min_confidence is not None:
            args["min_confidence"] = min_confidence
        if region is not None:
            args["region"] = region
        if languages is not None:
            args["languages"] = languages
        if fast is not None:
            args["fast"] = fast
        return self.call_tool("ocr_screen", args)

    def describe_screen(
        self,
        include_ocr: bool | None = None,
        include_screenshot: bool | None = None,
        engine: str | None = None,
        clickable_only: bool | None = None,
    ) -> Any:
        args: dict[str, Any] = {}
        if include_ocr is not None:
            args["include_ocr"] = include_ocr
        if include_screenshot is not None:
            args["include_screenshot"] = include_screenshot
        if engine is not None:
            args["engine"] = engine
        if clickable_only is not None:
            args["clickable_only"] = clickable_only
        return self.call_tool("describe_screen", args)

    # ==================== 5. 剪贴板 ====================

    def get_clipboard(self) -> Any:
        return self.call_tool("get_clipboard", {})

    def set_clipboard(self, text: str) -> Any:
        return self.call_tool("set_clipboard", {"text": text})

    # ==================== 6. App 管理与安装卸载 ====================

    def launch_app(self, bundle_id: str) -> Any:
        return self.call_tool("launch_app", {"bundle_id": bundle_id})

    def kill_app(self, bundle_id: str) -> Any:
        return self.call_tool("kill_app", {"bundle_id": bundle_id})

    def list_apps(self, app_type: str | None = None) -> Any:
        args: dict[str, Any] = {}
        if app_type is not None:
            args["type"] = app_type
        return self.call_tool("list_apps", args)

    def list_running_apps(self) -> Any:
        return self.call_tool("list_running_apps", {})

    def get_frontmost_app(self, debug: bool | None = None) -> Any:
        args: dict[str, Any] = {}
        if debug is not None:
            args["debug"] = debug
        return self.call_tool("get_frontmost_app", args)

    def get_app_info(self, bundle_id: str) -> Any:
        return self.call_tool("get_app_info", {"bundle_id": bundle_id})

    def install_app(self, path: str) -> Any:
        return self.call_tool("install_app", {"path": path})

    def uninstall_app(
        self,
        bundle_id: str | None = None,
        package_id: str | None = None,
    ) -> Any:
        args: dict[str, Any] = {}
        if bundle_id is not None:
            args["bundle_id"] = bundle_id
        if package_id is not None:
            args["package_id"] = package_id
        return self.call_tool("uninstall_app", args)

    # ==================== 7. 设备控制 / 信息 / URL / Shell ====================

    def open_url(self, url: str) -> Any:
        return self.call_tool("open_url", {"url": url})

    def get_device_info(self, debug: bool | None = None) -> Any:
        args: dict[str, Any] = {}
        if debug is not None:
            args["debug"] = debug
        return self.call_tool("get_device_info", args)

    def run_command(
        self, command: str, timeout: float | None = None
    ) -> Any:
        args: dict[str, Any] = {"command": command}
        if timeout is not None:
            args["timeout"] = timeout
        return self.call_tool("run_command", args)

    def get_brightness(self) -> Any:
        return self.call_tool("get_brightness", {})

    def set_brightness(self, level: float) -> Any:
        return self.call_tool("set_brightness", {"level": level})

    def get_volume(self) -> Any:
        return self.call_tool("get_volume", {})

    def set_volume(self, level: float) -> Any:
        return self.call_tool("set_volume", {"level": level})

    # ==================== 8. 文件系统与日志 ====================

    def list_dir(self, path: str) -> Any:
        return self.call_tool("list_dir", {"path": path})

    def read_file(
        self,
        path: str,
        binary: bool | None = None,
        max_bytes: int | None = None,
    ) -> Any:
        args: dict[str, Any] = {"path": path}
        if binary is not None:
            args["binary"] = binary
        if max_bytes is not None:
            args["max_bytes"] = max_bytes
        return self.call_tool("read_file", args)

    def write_file(
        self,
        path: str,
        content: str,
        encoding: str | None = None,
    ) -> Any:
        args: dict[str, Any] = {"path": path, "content": content}
        if encoding is not None:
            args["encoding"] = encoding
        return self.call_tool("write_file", args)

    def get_syslog(
        self,
        last_seconds: float | None = None,
        level: str | None = None,
        max_lines: int | None = None,
        process: str | None = None,
    ) -> Any:
        args: dict[str, Any] = {}
        if last_seconds is not None:
            args["last_seconds"] = last_seconds
        if level is not None:
            args["level"] = level
        if max_lines is not None:
            args["max_lines"] = max_lines
        if process is not None:
            args["process"] = process
        return self.call_tool("get_syslog", args)

    def get_crash_logs(
        self,
        bundle_id: str | None = None,
        limit: int | None = None,
    ) -> Any:
        args: dict[str, Any] = {}
        if bundle_id is not None:
            args["bundle_id"] = bundle_id
        if limit is not None:
            args["limit"] = limit
        return self.call_tool("get_crash_logs", args)

    def read_crash_log(self, path: str) -> Any:
        return self.call_tool("read_crash_log", {"path": path})