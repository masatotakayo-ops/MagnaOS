import sys; from PIL import Image
ims=[Image.open(x) for x in sys.argv[2:]]
W=Image.new('RGB',(sum(i.width+10 for i in ims),ims[0].height),'white'); x=0
for i in ims: W.paste(i,(x,0)); x+=i.width+10
W.save(sys.argv[1])
