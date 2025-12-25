import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card'
import { Button } from '@/components/ui/button'
import { ArrowLeft, Check } from 'lucide-react'
import { useNavigate } from 'react-router-dom'
import { useTranslation } from '@/lib/i18n'

export default function Settings() {
    const navigate = useNavigate()
    const { lang, setLang, t } = useTranslation()

    // Available languages
    const languages = [
        { code: 'uz', name: "O'zbekcha" },
        { code: 'ru', name: "Русский" },
        { code: 'en', name: "English" },
    ]

    return (
        <div className="p-4 max-w-md mx-auto space-y-4">
            <header className="mb-6">
                <Button variant="ghost" size="sm" onClick={() => navigate(-1)} className="pl-0">
                    <ArrowLeft className="h-4 w-4 mr-2" /> {t('back')}
                </Button>
                <h1 className="text-2xl font-bold mt-2">{t('settings')}</h1>
            </header>

            <Card>
                <CardHeader>
                    <CardTitle className="text-lg">{t('language')}</CardTitle>
                </CardHeader>
                <CardContent className="space-y-2">
                    {languages.map(l => (
                        <div
                            key={l.code}
                            className="flex items-center justify-between p-3 rounded-lg border cursor-pointer hover:bg-accent"
                            onClick={() => setLang(l.code)}
                        >
                            <span>{l.name}</span>
                            {lang === l.code && <Check className="h-4 w-4 text-primary" />}
                        </div>
                    ))}
                </CardContent>
            </Card>
        </div>
    )
}
