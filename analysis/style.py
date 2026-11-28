import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
INK="#10233A"; TEAL="#0F7B6C"; ORANGE="#C2410C"; GREY="#6B7A8F"; LIGHT="#E8EDF2"; MID="#3E5C76"
plt.rcParams.update({
 "font.family":"Open Sans","font.size":11,"axes.edgecolor":GREY,"axes.labelcolor":INK,
 "axes.titlecolor":INK,"axes.titlesize":13,"axes.titleweight":"semibold","axes.titlelocation":"left",
 "axes.spines.top":False,"axes.spines.right":False,"axes.grid":True,"grid.color":LIGHT,
 "grid.linewidth":1,"axes.axisbelow":True,"xtick.color":GREY,"ytick.color":GREY,
 "figure.facecolor":"white","axes.facecolor":"white","legend.frameon":False,
 "savefig.dpi":170,"savefig.bbox":"tight","savefig.facecolor":"white"})
def pct(x,_=None): return f"{x*100:.0f}%"
