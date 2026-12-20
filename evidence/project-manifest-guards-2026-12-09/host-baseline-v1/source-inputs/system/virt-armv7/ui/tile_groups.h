#ifndef MEILIS_PRIVATE_TILE_GROUPS_H
#define MEILIS_PRIVATE_TILE_GROUPS_H

#include "../experiments/organizer/text_input.h"

enum { TG_COUNT=2, TG_ACTIONS=8, TG_SLOTS=6, TG_NAME_BYTES=24, TG_NAME_CHARS=12, TE_GROUP_NAME=6 };
struct tg_group { bool active; char name[TG_NAME_BYTES+1]; };
struct tg_store { struct tg_group groups[TG_COUNT]; unsigned char owner[TG_ACTIONS+1]; };

static inline bool tg_name_valid(const char *name,size_t n)
{
    if(!n||n>TG_NAME_BYTES||!ti_utf8(name,n,false))return false;
    unsigned chars=0;bool visible=false;
    for(size_t i=0;i<n;i++){
        unsigned char c=(unsigned char)name[i];
        if((c&0xc0)!=0x80)chars++;
        if(c!=' ')visible=true;
    }
    return visible&&chars<=TG_NAME_CHARS;
}
static inline bool tg_rename(struct tg_store *s,unsigned g,const char *name,size_t n)
{
    if(!s||g>=TG_COUNT||!s->groups[g].active||!tg_name_valid(name,n))return false;
    char next[TG_NAME_BYTES+1];ti_wipe(next,sizeof next);
    for(size_t i=0;i<n;i++)next[i]=name[i];
    ti_wipe(s->groups[g].name,sizeof s->groups[g].name);
    for(size_t i=0;i<n;i++)s->groups[g].name[i]=next[i];
    ti_wipe(next,sizeof next);return true;
}
static inline bool tg_create(struct tg_store *s,unsigned g,const char *name,size_t n)
{
    if(!s||g>=TG_COUNT||s->groups[g].active||!tg_name_valid(name,n))return false;
    s->groups[g].active=true;
    return tg_rename(s,g,name,n);
}
static inline bool tg_assign(struct tg_store *s,unsigned action,unsigned group)
{
    if(!s||!action||action>TG_ACTIONS||group>TG_COUNT||(group&&!s->groups[group-1].active))return false;
    s->owner[action]=(unsigned char)group;return true;
}
static inline bool tg_dissolve(struct tg_store *s,unsigned g)
{
    if(!s||g>=TG_COUNT||!s->groups[g].active)return false;
    for(unsigned i=1;i<=TG_ACTIONS;i++)if(s->owner[i]==g+1)s->owner[i]=0;
    ti_wipe((char *)&s->groups[g],sizeof s->groups[g]);return true;
}
static inline unsigned tg_owner(const struct tg_store *s,unsigned action)
{
    if(!s||!action||action>TG_ACTIONS)return 0;
    unsigned g=s->owner[action];
    return g&&g<=TG_COUNT&&s->groups[g-1].active?g:0;
}
/* Projection never edits the legacy six slots; groups are not action IDs or app folders. */
static inline void tg_project(const struct tg_store *s,const unsigned char slots[TG_SLOTS],unsigned open,unsigned char out[TG_SLOTS])
{
    unsigned seen=0;
    if(open>TG_COUNT||(open&&!s->groups[open-1].active))open=0;
    for(unsigned i=0;i<TG_SLOTS;i++){
        unsigned id=slots[i],g=tg_owner(s,id);out[i]=0;
        if(id>TG_ACTIONS)continue;
        if(open){if(g==open)out[i]=(unsigned char)id;}
        else if(!g)out[i]=(unsigned char)id;
        else if(!(seen&(1u<<g))){out[i]=(unsigned char)(TG_ACTIONS+g);seen|=1u<<g;}
    }
}

#endif
