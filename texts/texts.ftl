start-message =
    <b>🤖 Я - бот, уведомляющий о новых проектах на Kwork</b>

    <blockquote>⚡️ Как только появится новый проект - ты будешь в курсе</blockquote>
    .btn = Перейти

error = <b>🤯 Упс, произошла ошибка!</b>
    .call = 🤯 Упс, произошла ошибка!

refreshed-project-refreshed-at =
    <blockquote>⏳ Обновлён: { DATETIME($refreshed_at, dateStyle: "short", timeStyle: "medium") }</blockquote>


refreshed-project =
    <b>💼 Проект: <i>«{ $name }»</i></b>

    { $hiring_percentage ->
        [None] • Количество предложений: { $offers }
        *[other] • Количество предложений: { $offers }
            • Нанято: { $hiring_percentage }%
    }
    • { $desired_budget ->
        [None] Бюджет до: { $permissible_budget }₽
        *[other] Бюджет до: { $permissible_budget }₽
            └ Желаемый: { $desired_budget }₽
    }
    <blockquote expandable>{ $description }</blockquote>
    .not-found-call = ❌ Проект не найден

fetched-new-project-notification =
    <b>💼 Обнаружен новый проект: <i>«{ $name }»</i></b>

    { $hiring_percentage ->
        [None] • Количество предложений: { $offers }
        *[other] • Количество предложений: { $offers }
            • Нанято: { $hiring_percentage }%
    }
    • { $desired_budget ->
        [None] Бюджет до: { $permissible_budget }₽
        *[other] Бюджет до: { $permissible_budget }₽
            └ Желаемый: { $desired_budget }₽
    }

    <blockquote expandable>{ $description }</blockquote>
    .btn = Перейти
    .refresh-btn = 🔄 Обновить
