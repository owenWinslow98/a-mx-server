import cv2

has_target = False
circle_radius = 5
MIN_RADIUS = 5
STEP_RADIUS = 2

TOOL_CIRCLE = 1
TOOL_SQUARE = 2
TOOL_TYPE = TOOL_CIRCLE

sourcePoint = None


def _square_rect(pos, size, x_extra=0):
    """返回以 pos 为中心、垂直边长为 size、水平边长为 size + x_extra 的 (top_left, bottom_right)。"""
    cx, cy = pos
    w = max(MIN_RADIUS, size + x_extra)
    h = max(MIN_RADIUS, size)

    half_w = w // 2
    half_h = h // 2
    top_left = (cx - half_w, cy - half_h)
    bottom_right = (cx + (w - half_w), cy + (h - half_h))
    return top_left, bottom_right, w, h


def _format_valid(pt):
    if sourcePoint is None or pt is None:
        return "None"
    diffx = pt[0] - sourcePoint[0]
    diffy = pt[1] - sourcePoint[1]
    return f"(pos[0]{'+' if diffx >= 0 else ''}{diffx}, pos[1]{'+' if diffy >= 0 else ''}{diffy})"


def _draw_overlay(state):
    temp = state["img"].copy()
    pos = state["target_pos"] if has_target else state["last_pos"]
    if pos is not None:
        color = (0, 0, 255) if has_target else (0, 255, 0)  # 锁定后改红色便于区分
        size = state["size"]
        if state["tool_type"] == TOOL_CIRCLE:
            cv2.circle(temp, pos, size, color, 2)
        else:
            x_extra = state["sq_x_extra"] if has_target else 0
            top_left, bottom_right, _, _ = _square_rect(pos, size, x_extra)
            cv2.rectangle(temp, top_left, bottom_right, color, 2)
    cv2.imshow("Editor", temp)


def imgToolInit():
    cv2.namedWindow("Editor", cv2.WINDOW_AUTOSIZE)


def mouse_callback(event, x, y, flags, param):
    global has_target
    if event == cv2.EVENT_LBUTTONDOWN:
        has_target = True
        param["target_pos"] = (x, y)
        param["last_pos"] = (x, y)
        param["sq_x_extra"] = 0  # 每次新锁定重置 X 轴额外扩展
        valid_str = _format_valid((x, y))

        if param["tool_type"] == TOOL_SQUARE:
            top_left, bottom_right, w, h = _square_rect((x, y), param["size"], param["sq_x_extra"])
            print(
                f"target locked: tool={param['tool_type']}, pos=({x}, {y}), "
                f"valid:{valid_str}, top_left={top_left}, bottom_right={bottom_right}, "
                f"size=({w}, {h})"
            )
        else:
            print(
                f"target locked: tool={param['tool_type']}, pos=({x}, {y}), "
                f"valid:{valid_str}, size={param['size']}"
            )
        _draw_overlay(param)
    elif event == cv2.EVENT_MOUSEMOVE:
        param["last_pos"] = (x, y)
        if not has_target:
            _draw_overlay(param)

def diff_points(point1, point2):
    diffx = point1[0] - point2[0]
    diffy = point1[1] - point2[1]
    return (diffx, diffy)

def imshowV2(curImg, source = (0,0)):
    global circle_radius, has_target, sourcePoint, TOOL_TYPE
    has_target = False
    sourcePoint = source

    init_size = max(MIN_RADIUS, circle_radius)
    if TOOL_TYPE == TOOL_SQUARE and circle_radius == 5:
        init_size = 5

    state = {
        "img": curImg.copy(),
        "size": init_size,
        "sq_x_extra": 0,
        "tool_type": TOOL_TYPE,
        "last_pos": None,
        "target_pos": None,
    }
    cv2.setMouseCallback("Editor", mouse_callback, state)
    cv2.circle(state["img"], sourcePoint, 5, (0, 0, 255), 2)
    cv2.imshow("Editor", state["img"])

    while True:
        key = cv2.waitKey(30) & 0xFF
        if key == 27:  # ESC
            break
        elif key == ord("1"):
            state["tool_type"] = TOOL_CIRCLE
            TOOL_TYPE = TOOL_CIRCLE
            print("tool -> circle (1)")
        elif key == ord("2"):
            state["tool_type"] = TOOL_SQUARE
            TOOL_TYPE = TOOL_SQUARE
            print("tool -> square (2)")
        elif key == ord("a"):
            state["size"] += STEP_RADIUS
        elif key == ord("d"):
            state["size"] = max(MIN_RADIUS, state["size"] - STEP_RADIUS)
        elif key in (ord("w"), ord("s")):
            if has_target and state["tool_type"] == TOOL_SQUARE and state["target_pos"] is not None:
                cur_w = max(MIN_RADIUS, state["size"] + state["sq_x_extra"])
                if key == ord("w"):
                    cur_w += STEP_RADIUS
                else:
                    cur_w = max(MIN_RADIUS, cur_w - STEP_RADIUS)
                state["sq_x_extra"] = cur_w - state["size"]

                top_left, bottom_right, w, h = _square_rect(
                    state["target_pos"], state["size"], state["sq_x_extra"]
                )

                

                print(
                    f"box updated: pos={state['target_pos']}, "
                    f"valid:{_format_valid(state['target_pos'])}, "
                    f"top_left={_format_valid(top_left)}, bottom_right={_format_valid(bottom_right)}, size=({w}, {h})"
                )
            else:
                continue
        elif key == ord("r"):  # 可选：按 r 取消锁定，重新跟随鼠标
            has_target = False
            state["target_pos"] = None
            state["sq_x_extra"] = 0
            print("target unlocked")
        else:
            continue

        _draw_overlay(state)

    circle_radius = state["size"]
    TOOL_TYPE = state["tool_type"]
    cv2.destroyWindow("Editor")
    return state["target_pos"], circle_radius