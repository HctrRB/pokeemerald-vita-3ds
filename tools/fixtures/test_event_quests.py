"""Exercise the party, shrine and ferry gates on the host from the repository root."""
import json
import os
import subprocess as sp
import tempfile
from pathlib import Path
n=99
def read(p):return Path(p).read_text(encoding="utf8")
def old(p):return sp.check_output(['git','show','7749f136:'+p]).decode()
for p,k in [('data/layouts/layouts.json','layouts'),('data/maps/map_groups.json','gMapGroup_Dungeons')]:
 a,b=json.loads(old(p))[k],json.loads(read(p))[k]
 assert b[:len(a)]==a and len(b)-len(a)=={97:1,98:3,99:6}[n]
 if k=='layouts':
  assert len(set(m['id'] for m in b))==len(b)
  for m in b[len(a):]:
   assert Path(m['blockdata_filepath']).stat().st_size==2*m['width']*m['height']
 else:
  assert len(set(b))==len(b)
  for name in b[len(a):]:
   m=json.loads(read('data/maps/'+name+'/map.json'))
   for w in m['warp_events']:
    if w['dest_map']=='MAP_DYNAMIC':continue
    dest=next(x for x in b+['EverGrandeCity'] if json.loads(read('data/maps/'+x+'/map.json'))['id']==w['dest_map'])
    assert 0<=int(w['dest_warp_id'])<len(json.loads(read('data/maps/'+dest+'/map.json'))['warp_events'])
assert read('data/specials.inc').startswith(old('data/specials.inc').rstrip())
def fn(p,s):
 text=read(p)
 i=text.index(s+'(void)\n{')
 return text[text.rindex('\n',0,i)+1:text.index('\n}',i)+2]
c="""
#include <assert.h>
typedef unsigned char u8, bool8;
typedef unsigned u32;
typedef short s16;
#define PARTY_SIZE 6
#define MAX_MON_MOVES 4
#define FALSE 0
#define TRUE 1
#define SPECIES_SOLROCK 10
#define SPECIES_LUNATONE 11
#define SPECIES_JIRACHI 12
#define MOVE_COSMIC_POWER 9
#define MON_DATA_SPECIES_OR_EGG 0
#define MON_DATA_MOVE1 1
int gPlayerParty[6][5];
#define GetMonData(p,i) ((*(p))[i])
"""
c+=fn('src/field_specials.c','CheckJirachiCosmicAlignment')
main="""
int main(void){
 assert(!CheckJirachiCosmicAlignment());
 gPlayerParty[0][0]=10;gPlayerParty[5][0]=11;
 assert(!CheckJirachiCosmicAlignment());
 for(int p=0;p<=5;p+=5)for(int m=1;m<=4;m++){
 gPlayerParty[p][m]=9; assert(CheckJirachiCosmicAlignment());
 gPlayerParty[5][0]=55;assert(!CheckJirachiCosmicAlignment());
 gPlayerParty[5][0]=11;gPlayerParty[p][m]=0;
 }
"""
p=read('data/maps/MossdeepCity_SpaceCenter_1F/scripts.inc')
assert p.index('checkitem ITEM_AURORA_TICKET')<p.index('giveitem ITEM_AURORA_TICKET')<p.index('Common_EventScript_ShowBagIsFull',p.index('giveitem ITEM_AURORA_TICKET'))<p.index('setflag FLAG_ENABLE_SHIP_BIRTH_ISLAND')<p.index('setflag FLAG_AURORA_TICKET_GIVEN')
if n>=98:
 c+="""
#define MAP_GROUP(x) 1
#define MAP_NUM(x) 2
struct save {struct {int x,y;}pos;struct {int mapGroup,mapNum;}location;} save={{3,6},{1,2}},*gSaveBlock1Ptr=&save;
enum {FLAG_SYS_GAME_CLEAR,FLAG_CELEBI_SHRINE_RESTORED,FLAG_CAUGHT_CELEBI,FLAG_DEFEATED_CELEBI,FLAG_CAUGHT_JIRACHI};
int flags[5];
#define FlagGet(k) flags[k]
"""
 c+=fn('src/fldeff_sweetscent.c','ShouldBloomCelebiMeadow')
 main+="""
 assert(!ShouldBloomCelebiMeadow());flags[0]=1;assert(!ShouldBloomCelebiMeadow());
 gPlayerParty[2][0]=12;assert(ShouldBloomCelebiMeadow());
 gPlayerParty[2][0]=55;assert(!ShouldBloomCelebiMeadow());flags[4]=1;
 for(int k=1;k<=3;k++){flags[k]=1;assert(!ShouldBloomCelebiMeadow());flags[k]=0;}
 for(int x=0;x<16;x++)for(int y=0;y<26;y++){
 save.pos.x=x;save.pos.y=y;
 assert(ShouldBloomCelebiMeadow()==(x>=3 && y>=6 && y<=23 && x<=(y<=13?11:13)));}
 save.pos.x=3;save.pos.y=6;save.location.mapGroup=0;assert(!ShouldBloomCelebiMeadow());
"""
if n==99:
 p=read('data/maps/AbandonedShip_FloodedHold/scripts.inc')
 assert p.index('finditem ITEM_OLD_SEA_MAP')<p.rindex('checkitem ITEM_OLD_SEA_MAP')<p.index('goto_if_eq VAR_RESULT, FALSE')<p.index('setflag FLAG_ENABLE_SHIP_FARAWAY_ISLAND')
with tempfile.TemporaryDirectory() as d:
 exe=Path(d)/'quest.exe'
 sp.run([os.environ.get('CC','cc'),'-std=c11','-Wall','-Werror','-x','c','-','-o',exe],input=(c+'\n'+main+'return 0;}').encode(),check=True)
 sp.run([exe],check=True)
print(n,'event gates, appended IDs, destination warp indices and layout sizes passed')
