from imgHelper import CircleBtn, SqureBtn
from helper import getPosByWord,posMapping,getTapParam

# retractNav(result, mcp)
def retractNav(result, mcp):
    pos = getPosByWord(result, "指引")
    if not pos:
        return False
    retractNavBtn = CircleBtn(pos[0] - 47, pos[1] - 13, 10)
    pos = retractNavBtn.pos()
    mappos = posMapping(pos[0], pos[1])
    params = getTapParam()
    mcp.tap_screen(mappos[0], mappos[1], params[0], params[1])