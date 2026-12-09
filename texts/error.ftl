entity-kind = { $entity_kind ->
    [KworkProject] Kwork проект
    [User] Пользователь
    *[other] Ресурс
}
    .gen = { $entity_kind ->
        [KworkProject] Kwork проекту
        [User] Пользователю
        *[other] Ресурсу
    }

fallback-error = <b>🤯 Упс, произошла ошибка!</b>
    .call = 🤯 Упс, произошла ошибка!

EntityNotFoundError =
    <b>❌ { entity-kind } не найден</b>

    <blockquote>ℹ️ Запрашиваемый { entity-kind } не существует или был удален</blockquote>
    .call = ❌ { entity-kind } не найден

AlreadyExistsError =
    <b>❌ Такой { entity-kind } уже существует</b>

    .call = ❌ Такой { entity-kind } уже существует

DomainPermissionDeniedError =
    <b>❌ Доступ к { entity-kind.gen } запрещён</b>

    <blockquote>ℹ️ У вас нет прав для выполнения этого действия</blockquote>
    .call = ❌ Доступ к { entity-kind.gen } запрещён

KworkProjectDataProviderNotFoundError =
    <b>❌ Проект не удалось найти на Kwork - он был закрыт или удалён</b>

    .call = ❌ Проект не удалось найти на Kwork - он был закрыт или удалён
