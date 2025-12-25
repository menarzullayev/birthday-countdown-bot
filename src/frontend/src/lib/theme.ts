import { useEffect } from 'react'
import WebApp from '@twa-dev/sdk'

export function useTelegramTheme() {
    useEffect(() => {
        // Function to update CSS variables from Telegram Theme Params
        const updateTheme = () => {
            const params = WebApp.themeParams
            const root = document.documentElement

            if (WebApp.colorScheme === 'dark') {
                root.classList.add('dark')
            } else {
                root.classList.remove('dark')
            }

            // Map Telegram colors to CSS vars if available
            if (params.bg_color) {
                root.style.setProperty('--background', hexToHsl(params.bg_color))
                root.style.setProperty('--card', hexToHsl(params.bg_color)) // Cards blend in or use secondary_bg_color
            }
            if (params.secondary_bg_color) {
                // Maybe use secondary bg for cards?
                // root.style.setProperty('--card', hexToHsl(params.secondary_bg_color))
            }
            if (params.text_color) {
                root.style.setProperty('--foreground', hexToHsl(params.text_color))
                root.style.setProperty('--card-foreground', hexToHsl(params.text_color))
                root.style.setProperty('--popover-foreground', hexToHsl(params.text_color))
            }
            if (params.button_color) {
                root.style.setProperty('--primary', hexToHsl(params.button_color))
            }
            if (params.button_text_color) {
                root.style.setProperty('--primary-foreground', hexToHsl(params.button_text_color))
            }
        }

        // Fallback for Local Dev / Browser without Telegram
        if (!WebApp.initData) {
            const prefersDark = window.matchMedia('(prefers-color-scheme: dark)').matches
            if (prefersDark) {
                document.documentElement.classList.add('dark')
            }
        }

        // Initial update
        updateTheme()

        // Listen for theme changes (not fully supported by all clients but good practice)
        WebApp.onEvent('themeChanged', updateTheme)

        return () => {
            WebApp.offEvent('themeChanged', updateTheme)
        }
    }, [])
}

// Helper: Convert HEX #RRGGBB to HSL (h s% l%) space-separated for Tailwind
function hexToHsl(hex: string): string {
    let r = 0, g = 0, b = 0;
    if (hex.length === 4) {
        r = parseInt("0x" + hex[1] + hex[1]);
        g = parseInt("0x" + hex[2] + hex[2]);
        b = parseInt("0x" + hex[3] + hex[3]);
    } else if (hex.length === 7) {
        r = parseInt("0x" + hex[1] + hex[2]);
        g = parseInt("0x" + hex[3] + hex[4]);
        b = parseInt("0x" + hex[5] + hex[6]);
    }

    r /= 255;
    g /= 255;
    b /= 255;
    const cmin = Math.min(r, g, b),
        cmax = Math.max(r, g, b),
        delta = cmax - cmin;

    let h = 0, s = 0, l = 0;

    if (delta === 0) h = 0;
    else if (cmax === r) h = ((g - b) / delta) % 6;
    else if (cmax === g) h = (b - r) / delta + 2;
    else h = (r - g) / delta + 4;

    h = Math.round(h * 60);
    if (h < 0) h += 360;

    l = (cmax + cmin) / 2;
    s = delta === 0 ? 0 : delta / (1 - Math.abs(2 * l - 1));

    s = +(s * 100).toFixed(1);
    l = +(l * 100).toFixed(1);

    return `${h} ${s}% ${l}%`;
}
