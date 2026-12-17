# klayout -b -rd in_gds=... -rd cell=... -rd out_png=... -r render_png.py
import pya
ly = pya.Layout()
ly.read(in_gds)
top = ly.cell(cell) if cell in [c.name for c in ly.each_cell()] else ly.top_cell()
tv = pya.Technology.technology_by_name("sg13g2")
lv = pya.LayoutView()
lv.show_layout(ly, False)
lv.max_hier()
lv.save_image(out_png, 1200, 900)
print("wrote", out_png)
