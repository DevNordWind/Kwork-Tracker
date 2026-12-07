start-message =
    <b>🤖 Я - бот, уведомляющий о новых проектах на Kwork</b>

    <blockquote>⚡️ Как только появится новый проект - ты будешь в курсе</blockquote>
    .btn = Перейти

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
