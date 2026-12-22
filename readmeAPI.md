// HTTP / 会话与通用接口
Response initialize(std::string protocol_version = "2025-11-25", std::string client_name = "ios-mcp-python-client", std::string client_version = "1.0.0");
Response call_tool(std::string name, JsonObject arguments = {});
Response list_tools();
Response health();
Response upload_file(std::string path);
BytesOrPath download_file(std::string remote_path, OptionalString local_path = std::nullopt);

// 1. 硬件按键
Response press_volume_up(OptionalDouble duration = std::nullopt);
Response press_volume_down(OptionalDouble duration = std::nullopt);
Response press_power(OptionalDouble duration = std::nullopt);
Response press_home(OptionalDouble duration = std::nullopt);
Response wake_and_home(OptionalString sequence = std::nullopt, OptionalDouble duration = std::nullopt, OptionalDouble delay_ms = std::nullopt);
Response toggle_mute(OptionalDouble duration = std::nullopt);

// 2. 触控手势
Response tap_screen(double x, double y);
Response tap_element(OptionalString text = std::nullopt, OptionalString identifier = std::nullopt, OptionalString match = std::nullopt, OptionalString role = std::nullopt, OptionalInt index = std::nullopt);
Response swipe_screen(double from_x, double from_y, double to_x, double to_y, OptionalDouble duration = std::nullopt, OptionalInt steps = std::nullopt);
Response long_press(double x, double y, OptionalDouble duration = std::nullopt);
Response double_tap(double x, double y, OptionalDouble interval = std::nullopt);
Response drag_and_drop(OptionalDouble from_x = std::nullopt, OptionalDouble from_y = std::nullopt, OptionalDouble to_x = std::nullopt, OptionalDouble to_y = std::nullopt, OptionalPointArray points = std::nullopt, OptionalDouble hold_duration = std::nullopt, OptionalDouble move_duration = std::nullopt, OptionalInt steps = std::nullopt);

// 3. 文字输入
Response input_text(std::string text);
Response type_text(std::string text, OptionalDouble delay_ms = std::nullopt);
Response press_key(std::string key);

// 4. 屏幕与无障碍 / OCR
Response get_screen_info();
Response screenshot(OptionalBool debug = std::nullopt);
Response get_ui_elements(OptionalBool clickable_only = std::nullopt, OptionalBool visible_only = std::nullopt, OptionalInt limit = std::nullopt, OptionalInt max_elements = std::nullopt, OptionalBool debug = std::nullopt);
Response get_element_at_point(double x, double y, OptionalBool debug = std::nullopt);
Response wait_for_element(OptionalString text = std::nullopt, OptionalString identifier = std::nullopt, OptionalString match = std::nullopt, OptionalString role = std::nullopt, OptionalDouble timeout_ms = std::nullopt, OptionalDouble interval_ms = std::nullopt);
Response wait_for_disappear(OptionalString text = std::nullopt, OptionalString identifier = std::nullopt, OptionalString match = std::nullopt, OptionalString role = std::nullopt, OptionalDouble timeout_ms = std::nullopt, OptionalDouble interval_ms = std::nullopt);
Response ocr_screen(OptionalString engine = std::nullopt, OptionalDouble min_confidence = std::nullopt, OptionalRect region = std::nullopt, OptionalStringArray languages = std::nullopt, OptionalBool fast = std::nullopt);
Response describe_screen(OptionalBool include_ocr = std::nullopt, OptionalBool include_screenshot = std::nullopt, OptionalString engine = std::nullopt, OptionalBool clickable_only = std::nullopt);

// 5. 剪贴板
Response get_clipboard();
Response set_clipboard(std::string text);

// 6. App 管理与安装卸载
Response launch_app(std::string bundle_id);
Response kill_app(std::string bundle_id);
Response list_apps(OptionalString app_type = std::nullopt);
Response list_running_apps();
Response get_frontmost_app(OptionalBool debug = std::nullopt);
Response get_app_info(std::string bundle_id);
Response install_app(std::string path);
Response uninstall_app(OptionalString bundle_id = std::nullopt, OptionalString package_id = std::nullopt);

// 7. 设备控制 / 信息 / URL / Shell
Response open_url(std::string url);
Response get_device_info(OptionalBool debug = std::nullopt);
Response run_command(std::string command, OptionalDouble timeout = std::nullopt);
Response get_brightness();
Response set_brightness(double level);
Response get_volume();
Response set_volume(double level);

// 8. 文件系统与日志
Response list_dir(std::string path);
Response read_file(std::string path, OptionalBool binary = std::nullopt, OptionalInt max_bytes = std::nullopt);
Response write_file(std::string path, std::string content, OptionalString encoding = std::nullopt);
Response get_syslog(OptionalDouble last_seconds = std::nullopt, OptionalString level = std::nullopt, OptionalInt max_lines = std::nullopt, OptionalString process = std::nullopt);
Response get_crash_logs(OptionalString bundle_id = std::nullopt, OptionalInt limit = std::nullopt);
Response read_crash_log(std::string path);