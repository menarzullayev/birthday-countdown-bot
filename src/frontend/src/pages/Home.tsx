import { useEffect, useState } from 'react'
import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card'
import { Button } from '@/components/ui/button'
import { fetchAPI, type Birthday } from '@/lib/api'
import { Plus } from 'lucide-react'
import { Link } from 'react-router-dom'

import { Trash2, Settings as SettingsIcon, Pencil } from 'lucide-react'


import WebApp from '@twa-dev/sdk'
import { useTranslation } from '@/lib/i18n'

export default function Home() {
    const { t } = useTranslation()
    const [birthdays, setBirthdays] = useState<Birthday[]>([])
    const [loading, setLoading] = useState(true)

    const loadBirthdays = () => {
        setLoading(true)
        fetchAPI('/birthdays')
            .then(data => setBirthdays(data.birthdays))
            .catch(err => console.error(err))
            .finally(() => setLoading(false))
    }

    useEffect(loadBirthdays, [])

    const handleDelete = (id: number, name: string) => {
        // Fallback for local testing where WebApp is not fully active
        if (WebApp.platform === 'unknown' || !WebApp.initData) {
            if (window.confirm(`${t('delete_confirm')} ${name}?`)) {
                fetchAPI(`/birthdays/${id}`, { method: 'DELETE' })
                    .then(() => loadBirthdays())
                    .catch(e => alert(`${t('error')}: ${e}`))
            }
            return
        }

        WebApp.showPopup({
            title: t('delete'),
            message: `${t('delete_confirm')} ${name}?`,
            buttons: [
                { id: 'delete', type: 'destructive', text: t('delete') },
                { id: 'cancel', type: 'cancel' }
            ]
        }, async (btnId) => {
            if (btnId === 'delete') {
                try {
                    await fetchAPI(`/birthdays/${id}`, { method: 'DELETE' })
                    loadBirthdays()
                } catch (e) {
                    WebApp.showAlert(`${t('error')}: ${e}`)
                }
            }
        })
    }

    return (
        <div className="p-4 space-y-4 max-w-md mx-auto">
            <header className="flex justify-between items-center mb-6">
                <div className="flex items-center gap-2">
                    <h1 className="text-2xl font-bold">🎂 {t('birthdays')}</h1>
                </div>
                <div className="flex gap-2">
                    <Link to="/settings">
                        <Button variant="ghost" size="icon" className="rounded-full">
                            <SettingsIcon className="h-5 w-5" />
                        </Button>
                    </Link>
                    <Link to="/add">
                        <Button size="icon" className="rounded-full">
                            <Plus className="h-5 w-5" />
                        </Button>
                    </Link>
                </div>
            </header>

            {loading ? (
                <div className="text-center text-muted-foreground p-10">{t('loading')}</div>
            ) : birthdays.length === 0 ? (
                <Card className="text-center p-6">
                    <CardContent>
                        <p className="text-muted-foreground mb-4">{t('no_birthdays')}</p>
                        <Link to="/add">
                            <Button>{t('add_first')}</Button>
                        </Link>
                    </CardContent>
                </Card>
            ) : (
                <div className="space-y-3">
                    {birthdays.map((b) => (
                        <Card key={b.id} className="cursor-pointer hover:bg-accent/50 transition">
                            <CardHeader className="p-4">
                                <div className="flex justify-between items-center">
                                    <Link to="/milestones" className="flex-1">
                                        <CardTitle className="text-lg">{b.name}</CardTitle>
                                        <span className="text-sm font-medium bg-primary/10 text-primary px-2 py-1 rounded inline-block mt-1">
                                            {b.day}.{b.month} {b.year && `(${b.year})`}
                                        </span>
                                    </Link>
                                    <div className="flex gap-1">
                                        <Link to={`/edit/${b.id}`}>
                                            <Button variant="ghost" size="icon" className="text-muted-foreground hover:text-primary hover:bg-primary/10"
                                                onClick={(e) => e.stopPropagation()}
                                            >
                                                <Pencil className="h-4 w-4" />
                                            </Button>
                                        </Link>
                                        <Button variant="ghost" size="icon" className="text-destructive hover:text-destructive hover:bg-destructive/10"
                                            onClick={(e) => { e.stopPropagation(); handleDelete(b.id, b.name) }}
                                        >
                                            <Trash2 className="h-4 w-4" />
                                        </Button>
                                    </div>
                                </div>
                            </CardHeader>
                        </Card>
                    ))}
                </div>
            )}
        </div>
    )
}
