#include "adaptive.h"

static struct adaptive_status service_info(enum adaptive_service service)
{
    enum adaptive_state local=ADAPT_UNAVAILABLE;
    unsigned bridge=0;
    switch(service){
        case ADAPT_CALL: bridge=android?4:0; break;
        case ADAPT_SMS: bridge=android?5:0; break;
        case ADAPT_BROWSER: bridge=1; break;
        case ADAPT_WIFI: case ADAPT_BLUETOOTH: bridge=android?10:0; break;
        case ADAPT_SOUND: bridge=3; break;
        case ADAPT_SAVE:
            local=android?ADAPT_UNKNOWN:volume==1?ADAPT_LOCAL:volume<0?ADAPT_FAILED:ADAPT_SESSION;
            break;
        case ADAPT_INPUT: local=android?ADAPT_UNKNOWN:pointer_active||keyboard_active?ADAPT_LOCAL:ADAPT_UNAVAILABLE; break;
        case ADAPT_CALC: case ADAPT_CLOCK: local=ADAPT_LOCAL; break;
        default: return (struct adaptive_status){ADAPT_UNKNOWN,0};
    }
    return adaptive_resolve(local,bridge);
}
static const char *service_name(enum adaptive_service service)
{
    static const char *const names[]={"Звонки","СМС","Браузер","Wi-Fi","Bluetooth",
        "Звук","Сохранение настроек","Ввод","Калькулятор","Часы"};
    return (unsigned)service<ADAPT_COUNT?names[service]:"Неизвестная функция";
}
static const char *service_state_name(enum adaptive_state state)
{
    static const char *const names[]={"Не проверено","Недоступно","В MEILIS","В памяти","Внешний мост","Ошибка"};
    return (unsigned)state<=ADAPT_FAILED?names[state]:names[0];
}
static const char *service_detail(enum adaptive_service service)
{
    struct adaptive_status status=service_info(service);
    if(status.state==ADAPT_EXTERNAL)return "Обработчик и результат не подтверждены.";
    if(status.state==ADAPT_FAILED)return "Запись остановлена. Сохраните в редакторе.";
    if(status.state==ADAPT_SESSION)return "Без диска: только до перезапуска.";
    if(status.state==ADAPT_UNKNOWN)return "Адаптер есть, runtime не проверен.";
    if(status.state==ADAPT_LOCAL&&service==ADAPT_SAVE)return "Настройки на отдельном диске MEILUI01.";
    if(status.state==ADAPT_LOCAL)return "Доступно внутри собственной MEILIS.";
    if(service==ADAPT_CALL||service==ADAPT_SMS)return "Нет модема. Номер и черновик доступны.";
    return "Нет поддерживаемого драйвера или устройства.";
}
