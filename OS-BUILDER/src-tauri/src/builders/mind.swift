import Foundation
#if canImport(FoundationModels)
import FoundationModels
#endif
@main struct Mind {
    static func main() async {
        #if canImport(FoundationModels)
        if #available(macOS 26.0, *) {
            let model=SystemLanguageModel.default
            guard case .available=model.availability else {
                print("Локальная модель Apple сейчас недоступна. Проверка устройств работает без ИИ.")
                return
            }
            guard let prompt=readLine(), !prompt.isEmpty else {print("available");return}
            do {
                let session=LanguageModelSession(model:model,instructions:"Вы помощник MEILIS Mind. Отвечай кратко по-русски. Возможности виртуальной системы: QEMU ARMv7, 512 МБ, экран, мышь, часы. Главная кнопка собирает и запускает собственное ядро MEILIS OS. Android не нужен. Установка ядра на смартфоны и iOS недоступна. Только советы, никаких действий.")
                print(try await session.respond(to:String(prompt.prefix(600))).content)
            } catch {print("Локальная модель не ответила. \(error.localizedDescription)")}
            return
        }
        #endif
        print("На этом Mac нет доступной локальной модели Apple.")
    }
}
