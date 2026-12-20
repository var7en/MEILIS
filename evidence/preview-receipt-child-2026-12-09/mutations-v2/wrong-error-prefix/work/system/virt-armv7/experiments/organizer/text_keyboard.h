#ifndef MEILIS_EXPERIMENT_TEXT_KEYBOARD_H
#define MEILIS_EXPERIMENT_TEXT_KEYBOARD_H

#include "text_input.h"

enum ti_layout { TI_QWERTY, TI_JCUKEN };

static inline size_t ti_keymap(enum ti_layout layout, bool shift, unsigned code, char out[5])
{
    static const struct { unsigned code; uint32_t en, upper, ru, ru_upper; } keys[] = {
        {2,'1','!','1','!'},{3,'2','@','2','"'},{4,'3','#','3',0x2116},
        {5,'4','$','4',';'},{6,'5','%','5','%'},{7,'6','^','6',':'},
        {8,'7','&','7','?'},{9,'8','*','8','*'},{10,'9','(','9','('},
        {11,'0',')','0',')'},{12,'-','_','-','_'},{13,'=','+','=','+'},
        {16,'q','Q',0x439,0x419},{17,'w','W',0x446,0x426},
        {18,'e','E',0x443,0x423},{19,'r','R',0x43a,0x41a},
        {20,'t','T',0x435,0x415},{21,'y','Y',0x43d,0x41d},
        {22,'u','U',0x433,0x413},{23,'i','I',0x448,0x428},
        {24,'o','O',0x449,0x429},{25,'p','P',0x437,0x417},
        {26,'[','{',0x445,0x425},{27,']','}',0x44a,0x42a},
        {30,'a','A',0x444,0x424},{31,'s','S',0x44b,0x42b},
        {32,'d','D',0x432,0x412},{33,'f','F',0x430,0x410},
        {34,'g','G',0x43f,0x41f},{35,'h','H',0x440,0x420},
        {36,'j','J',0x43e,0x41e},{37,'k','K',0x43b,0x41b},
        {38,'l','L',0x434,0x414},{39,';',':',0x436,0x416},
        {40,'\'','"',0x44d,0x42d},{41,'`','~',0x451,0x401},
        {43,'\\','|','\\','/'},{44,'z','Z',0x44f,0x42f},
        {45,'x','X',0x447,0x427},{46,'c','C',0x441,0x421},
        {47,'v','V',0x43c,0x41c},{48,'b','B',0x438,0x418},
        {49,'n','N',0x442,0x422},{50,'m','M',0x44c,0x42c},
        {51,',','<',0x431,0x411},{52,'.','>',0x44e,0x42e},
        {53,'/','?','.',','},{57,' ',' ',' ',' '}
    };
    if (!out || (layout != TI_QWERTY && layout != TI_JCUKEN)) return 0;
    for (size_t i = 0; i < sizeof keys / sizeof *keys; ++i) {
        if (keys[i].code != code) continue;
        uint32_t cp = layout == TI_QWERTY ? (shift ? keys[i].upper : keys[i].en) :
            (shift ? keys[i].ru_upper : keys[i].ru);
        size_t n;
        if (cp < 0x80) { out[0] = (char)cp; n = 1; }
        else if (cp < 0x800) { out[0] = (char)(0xc0 | (cp >> 6)); out[1] = (char)(0x80 | (cp & 63)); n = 2; }
        else { out[0] = (char)(0xe0 | (cp >> 12)); out[1] = (char)(0x80 | ((cp >> 6) & 63)); out[2] = (char)(0x80 | (cp & 63)); n = 3; }
        out[n] = 0;
        return n;
    }
    return 0;
}

/* Shared dispatch for a future on-screen key and an evdev key-down, not a device driver. */
static inline bool ti_key(struct ti_field *f, uint64_t token, enum ti_layout layout, bool shift, unsigned code)
{
    switch (code) {
        case 14: return ti_delete(f, token, false);
        case 111: return ti_delete(f, token, true);
        case 105: return ti_move(f, token, false, shift);
        case 106: return ti_move(f, token, true, shift);
        case 102: return ti_active(f, token) && ti_select(f, token, shift ? f->anchor : 0, 0);
        case 107: return ti_active(f, token) && ti_select(f, token, shift ? f->anchor : f->length, f->length);
        case 28: return ti_insert(f, token, "\n", 1);
        case 15: return ti_insert(f, token, "\t", 1);
        default: {
            char text[5]; size_t n = ti_keymap(layout, shift, code, text);
            return n && ti_insert(f, token, text, n);
        }
    }
}

#endif
