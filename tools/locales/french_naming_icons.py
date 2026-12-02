"""Original fallback naming-screen icons for the French Vita build."""


def pack_tiles(pixels):
    """Pack a rectangular canvas into row-major GBA 4bpp tiles."""
    height, width = len(pixels), len(pixels[0])
    return bytes(
        pixels[y][x] | (pixels[y][x + 1] << 4)
        for top in range(0, height, 8)
        for left in range(0, width, 8)
        for y in range(top, top + 8)
        for x in range(left, left + 8, 2)
    )


def page_icon(first, second, third, background):
    # Two subsprites cover the first three tiles. White is palette index 1.
    pixels = [[background] * 24 for _ in range(8)]
    for left, glyph in zip((3, 10, 17), (first, second, third)):
        for y, row in enumerate(glyph.split(), start=1):
            for x, pixel in enumerate(row, start=left):
                if pixel == "#":
                    pixels[y][x] = 1
    return pack_tiles(pixels)


def back_icon():
    # Five tiles per row match sSubsprites_Button. Index zero is transparent.
    pixels = [[0] * 40 for _ in range(24)]
    for y in range(3, 21):
        for x in range(2, 38):
            pixels[y][x] = 3 if y in (3, 20) or x in (2, 37) else 12
    # A centered left arrow marks the backspace action.
    for y in range(7, 17):
        for x in range(12 + abs(11 - y), 19):
            pixels[y][x] = 1
    for y in range(10, 14):
        pixels[y][18:28] = [1] * 10
    return pack_tiles(pixels)


def naming_icons():
    # The French cartridge has an older layout for these four controls.
    icons = {
        "back_button": back_icon(),
        "page_swap_upper": page_icon(".##. #..# #### #..# #..#", "###. #..# ###. #..# ###.", ".### #... #... #... .###", 6),
        "page_swap_lower": page_icon(".... .##. ...# .### .###", "#... #... ###. #..# ###.", ".... .### #... #... .###", 9),
        "page_swap_others": page_icon(".#.. ##.. .#.. .#.. ###.", ".##. #..# ..#. .#.. ####", "###. ...# .##. ...# ###.", 10),
    }
    return {f"graphics/naming_screen/{name}.4bpp": data for name, data in icons.items()}
