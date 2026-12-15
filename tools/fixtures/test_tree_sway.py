"""Run the Vita tree card generators and production sway partition on the host."""
import os
from pathlib import Path
import subprocess
import tempfile

ROOT = Path(__file__).resolve().parents[2]
VOXEL = ROOT / 'src/platform/voxel'
tree = (VOXEL/'voxel_tree.c').read_text()
renderer = (VOXEL/'voxel_renderer.c').read_text()


def function(text, name):
    pos = text.index(name+'(')
    return text[text.rindex('\n', 0, pos):text.index('\n}', pos)+2]


source = r"""
#include <assert.h>
#include <string.h>
#include <math.h>
#include <stdint.h>
#include <stdbool.h>
#include "voxel_tree.h"
typedef struct {float y,u,v; uint8_t a;} VoxelGlVertex;
static VoxelGlVertex sTreeSwayTmp[64], out[64];
static int n;
void VoxelBuilder_Quad(VoxelBuilder *q,const VoxelVertex *a,const VoxelVertex *b,
                       const VoxelVertex *c,const VoxelVertex *d)
{
    const VoxelVertex *points[]={a,b,c,a,c,d};
    assert(q->rounded);
    for(int i=0;i<6;i++){
        const VoxelVertex *v=points[i];
        out[n++]=(VoxelGlVertex){v->y+q->lift,v->u,v->v,0};
    }
}
"""
source += '\n'.join(line for line in tree.splitlines() if line.startswith('#define TEX_'))
source += function(tree,'EmitTallGrass') + function(tree,'EmitFlowers')
source += function(renderer,'TagAndPartitionTreeSway')
source += r"""
int main(void){
    VoxelBuilder q={0};
    uint8_t opaque[32]={0};
    uint32_t count;
    q.lift=3.0f;
    EmitTallGrass(&q,0,0,false);
    EmitTallGrass(&q,1,1,true);
    EmitFlowers(&q,2,2);
    assert(!q.rounded && n==24);
    assert(out[0].u*128==80 && (1-out[0].v)*256==32);
    assert(out[6].u*128==112 && (1-out[6].v)*256==240);
    assert(out[12].u*128==96 && (1-out[12].v)*256==240);
    assert(TagAndPartitionTreeSway(out,n,opaque,&count)==0);
    for(int i=0;i<n;i++) assert(out[i].a==((i%6==0||i%6==1||i%6==3)?65:255));
    for(int i=0;i<n;i++) out[i].y=5;
    assert(TagAndPartitionTreeSway(out,n,opaque,&count)==24);
    for(int i=0;i<6;i++){
        out[i].y=(i%6==0||i%6==1||i%6==3)?1:0;
        out[i].v=1-112.0f/256;
        out[i].u=0;
    }
    assert(TagAndPartitionTreeSway(out,6,opaque,&count)==6);
    return 0;
}
"""
atlas = (ROOT/'assets/voxel/trees.rgba5551').read_bytes()
assert len(atlas)==128*256*2
for y in (240,248):
    i=(y*128+96*8)*2
    assert atlas[i:i+512]==bytes(512)
with tempfile.TemporaryDirectory() as d:
    p=Path(d)/'trees.c'
    p.write_text(source)
    binary=p.with_suffix('.exe')
    subprocess.run([os.environ.get('CC','gcc'),'-std=c99','-I',VOXEL,p,'-lm','-o',binary],check=True)
    subprocess.run([binary],check=True)
print('Grass, ash and flowers: original card counts, fixed feet, moving tips, flat ground, reserved slots passed.')

