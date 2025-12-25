import { useState, useEffect } from 'react'

const translations: Record<string, Record<string, string>> = {
    uz: {
        birthdays: "Tug'ilgan kunlar",
        add: "Qo'shish",
        no_birthdays: "Tug'ilgan kunlar yo'q.",
        add_first: "Birinchi tug'ilgan kunni qo'shing",
        settings: "Sozlamalar",
        language: "Til",
        back: "Orqaga",
        save: "Saqlash",
        name: "Ism",
        day: "Kun",
        month: "Oy",
        year: "Yil (ixtiyoriy)",
        delete: "O'chirish",
        delete_confirm: "Haqiqatan ham o'chirmoqchimisiz?",
        cancel: "Bekor qilish",
        milestones: "Muhim sanalar",
        loading: "Yuklanmoqda...",
        error: "Xatolik",
        saved: "Saqlandi"
    },
    en: {
        birthdays: "Birthdays",
        add: "Add",
        no_birthdays: "No birthdays found.",
        add_first: "Add First Birthday",
        settings: "Settings",
        language: "Language",
        back: "Back",
        save: "Save",
        name: "Name",
        day: "Day",
        month: "Month",
        year: "Year (Optional)",
        delete: "Delete",
        delete_confirm: "Are you sure you want to delete?",
        cancel: "Cancel",
        milestones: "Smart Milestones",
        loading: "Loading...",
        error: "Error",
        saved: "Saved"
    },
    ru: {
        birthdays: "Дни рождения",
        add: "Добавить",
        no_birthdays: "Дни рождения не найдены.",
        add_first: "Добавить первый",
        settings: "Настройки",
        language: "Язык",
        back: "Назад",
        save: "Сохранить",
        name: "Имя",
        day: "День",
        month: "Месяц",
        year: "Год (необязательно)",
        delete: "Удалить",
        delete_confirm: "Вы уверены, что хотите удалить?",
        cancel: "Отмена",
        milestones: "Важные даты",
        loading: "Загрузка...",
        error: "Ошибка",
        saved: "Сохранено"
    }
}

export function useTranslation() {
    const [lang, setLangState] = useState(localStorage.getItem('app_lang') || 'uz')

    useEffect(() => {
        localStorage.setItem('app_lang', lang)
    }, [lang])

    const setLang = (l: string) => {
        setLangState(l)
    }

    const t = (key: string) => {
        return translations[lang]?.[key] || key
    }

    return { lang, setLang, t }
}
