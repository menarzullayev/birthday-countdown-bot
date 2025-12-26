import WebApp from '@twa-dev/sdk'

const API_BASE = "/birthday-bot/api" // Relative path, assuming hosted on same origin or proxy

export async function fetchAPI(endpoint: string, options: RequestInit = {}) {
    // Get Init Data from Telegram WebApp
    const initData = WebApp.initData

    const headers = {
        'Content-Type': 'application/json',
        'X-Telegram-Init-Data': initData,
        ...options.headers,
    }

    const response = await fetch(`${API_BASE}${endpoint}`, {
        ...options,
        headers,
    })

    if (!response.ok) {
        throw new Error(`API Error: ${response.statusText}`)
    }

    return response.json()
}

export type Birthday = {
    id: number
    name: string
    day: number
    month: number
    year?: number
}
