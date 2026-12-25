import glob
from PIL import Image,ImageDraw
L='PavingStones128 PavingStones036 concrete_pavers_02 PavingStones092 PavingStones135 PavingStones046 PavingStones116 Bricks093 sandstone_blocks_08 white_sandstone_blocks_02 Bricks101 red_brick_03 stone_tile_wall'.split()
S=Image.new('RGB',(5*480,3*480))
for i,n in enumerate(L):
    f=(glob.glob(n+'/*_Color.jpg')+glob.glob(n+'/diff.jpg'))[0]; im=Image.open(f); print(n,im.size)
    im=im.convert('RGB').resize((476,476),3); ImageDraw.Draw(im).text((5,5),n,fill=(255,0,0)); S.paste(im,(i%5*480,i//5*480))
S.save('../grezzi.jpg',quality=88)
