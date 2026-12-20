#ifndef MEILIS_PRIVATE_NOTE_UI_H
#define MEILIS_PRIVATE_NOTE_UI_H

#include "../experiments/note/note_store.h"

enum nui_phase { NUI_OPEN, NUI_SAVED, NUI_DIRTY, NUI_FAILED, NUI_UNCERTAIN };
struct nui_state {
    struct n_state store;
    enum nui_phase phase;
    unsigned field;
    bool attempted, composing, close_prompt;
};
static struct nui_state persistent_note;

static bool nui_ready(void *context)
{
    (void)context; uint32_t capacity;
    return block_capacity(&capacity) && capacity == N_CAPACITY;
}
static bool nui_read(void *context, uint32_t sector, uint8_t *out)
{
    (void)context; return block_read_sector(sector, out) == BLOCK_OK;
}
static bool nui_write(void *context, uint32_t sector, const uint8_t *in)
{
    (void)context; return block_experiment_write(sector, in) == BLOCK_OK;
}
static bool nui_flush(void *context)
{
    (void)context; return block_experiment_flush() == BLOCK_OK;
}
static const struct n_io nui_io = {0, nui_ready, nui_read, nui_write, nui_flush};

static inline unsigned nui_length(const char *text, unsigned capacity)
{
    unsigned length = 0;
    while (length < capacity && text[length]) ++length;
    return length;
}
static bool nui_open(void)
{
    if (persistent_note.attempted) return persistent_note.store.active;
    persistent_note.attempted = true;
    if (!n_open(&persistent_note.store, &nui_io)) {
        persistent_note.phase = NUI_FAILED; return false;
    }
    persistent_note.composing = true;
    persistent_note.phase = NUI_SAVED;
    return true;
}
static bool nui_prepare(void)
{
    struct n_state *s = &persistent_note.store;
    char title[N_TITLE + 1], body[N_BODY + 1];
    unsigned title_length = nui_length(s->draft.title, N_TITLE + 1);
    unsigned body_length = nui_length(s->draft.body, N_BODY + 1);
    n_wipe(title, sizeof title); n_wipe(body, sizeof body);
    n_copy(title, s->draft.title, title_length);
    n_copy(body, s->draft.body, body_length);
    bool valid = title_length <= N_TITLE && body_length <= N_BODY &&
        n_edit(s, s->session, false, title, title_length) &&
        n_edit(s, s->session, true, body, body_length);
    n_wipe(title, sizeof title); n_wipe(body, sizeof body);
    if (!valid) return false;
    persistent_note.phase = NUI_DIRTY;
    return true;
}
static enum n_outcome nui_save(void)
{
    struct n_state *s = &persistent_note.store;
    if (!nui_prepare()) { persistent_note.phase = NUI_FAILED; return N_REJECTED; }
    enum n_outcome result = n_save(s, &nui_io, s->session, s->document.revision);
    persistent_note.phase = result == N_ACKNOWLEDGED ? NUI_SAVED :
        result == N_UNCONFIRMED ? NUI_UNCERTAIN : NUI_FAILED;
    return result;
}
static void nui_close(bool discard)
{
    if (persistent_note.store.active) (void)n_close(&persistent_note.store,
        persistent_note.store.session, discard);
    ti_wipe((char *)&persistent_note, sizeof persistent_note);
    organizer.active = false;
}
static bool nui_back(void)
{
    if (!persistent_note.attempted || !persistent_note.store.active) {
        organizer.active = false; return true;
    }
    if (persistent_note.field) { te_blur(&editor); persistent_note.field = 0; return true; }
    if (persistent_note.close_prompt) { persistent_note.close_prompt = false; return true; }
    if (persistent_note.store.dirty) { persistent_note.close_prompt = true; return true; }
    nui_close(false); return true;
}
static const char *nui_status(void)
{
    switch (persistent_note.phase) {
    case NUI_SAVED: return "Сохранено: подтверждено";
    case NUI_DIRTY: return "Есть несохраненные изменения";
    case NUI_UNCERTAIN: return "Результат сохранения не подтвержден";
    case NUI_FAILED: return "Сохранение отклонено: текст сохранен";
    default: return "Открытие экспериментальной заметки";
    }
}
static void nui_ui(bool render, unsigned x, unsigned y)
{
    if (!nui_open()) {
        if (render) {
            text(24,101,"Заметка / эксперимент",2,INK);
            text(24,140,"Хранилище недоступно или снимок отклонен.",0,INK);
            text(24,170,"Запись не начиналась.",0,INK);
            action_button(24,706,432,"Назад",false);
        } else if (is_inside((struct box){24,706,432,48},x,y)) organizer.active=false;
        return;
    }
    struct n_state *s = &persistent_note.store;
    if (persistent_note.close_prompt) {
        if (render) {
            text(24,102,"Несохраненные изменения",2,INK);
            text(24,144,"Сохранить и закрыть только после подтверждения.",0,INK);
            text(24,170,"При ошибке текст останется в редакторе.",0,INK);
            action_button(24,706,136,"Отмена",false);
            action_button(172,706,136,"Без сохранения",false);
            action_button(320,706,136,"Сохранить",true);
        } else if (is_inside((struct box){24,706,136,48},x,y)) persistent_note.close_prompt=false;
        else if (is_inside((struct box){172,706,136,48},x,y)) nui_close(true);
        else if (is_inside((struct box){320,706,136,48},x,y) && nui_save()==N_ACKNOWLEDGED) nui_close(false);
        return;
    }
    if (persistent_note.field) {
        if (render) {
            text(24,106,persistent_note.field==TE_ORG_TITLE?"Заголовок / 64 байта":"Текст / 256 байт",2,INK);
            organizer_text(); type_keys(true,0,0);
            text(24,387,"Изменения пока не сохранены.",0,INK);
            action_button(24,706,432,"Готово",true);
        } else if (is_inside((struct box){24,706,432,48},x,y)) {
            te_blur(&editor); persistent_note.field=0; (void)nui_prepare();
        } else type_keys(false,x,y);
        return;
    }
    if (render) {
        text(24,101,"Заметка / эксперимент",2,INK);
        text(24,128,nui_status(),0,INK);
        action_button(24,151,432,"Заголовок  >",false); organizer_preview(s->draft.title,221);
        action_button(24,237,432,"Текст  >",false); organizer_preview(s->draft.body,307);
        text(24,566,s->read_only?"Восстановление только для чтения.":"ID и версия проверяются при сохранении.",0,INK);
        action_button(24,706,208,"Закрыть",false);
        action_button(240,706,216,"Сохранить",true);
    } else if (is_inside((struct box){24,151,432,48},x,y) || is_inside((struct box){24,237,432,48},x,y)) {
        te_blur(&editor); persistent_note.field=y<230?TE_ORG_TITLE:TE_ORG_BODY;
    } else if (is_inside((struct box){24,706,208,48},x,y)) {
        (void)nui_back();
    } else if (is_inside((struct box){240,706,216,48},x,y)) {
        (void)nui_save();
    }
}
#endif
