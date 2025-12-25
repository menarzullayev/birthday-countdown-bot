import { useState } from 'react'
import { Button } from '@/components/ui/button'
import { Card, CardContent } from '@/components/ui/card'
import { fetchAPI } from '@/lib/api'
import { useNavigate } from 'react-router-dom'
import { ArrowLeft } from 'lucide-react'
import { useTranslation } from '@/lib/i18n'

export default function AddBirthday() {
    const navigate = useNavigate()
    const { t } = useTranslation()
    const [name, setName] = useState('')
    const [day, setDay] = useState('')
    const [month, setMonth] = useState('')
    const [year, setYear] = useState('')
    const [loading, setLoading] = useState(false)

    const handleSubmit = async (e: React.FormEvent) => {
        e.preventDefault()
        setLoading(true)
        try {
            await fetchAPI('/birthdays', {
                method: 'POST',
                body: JSON.stringify({
                    name,
                    day: parseInt(day),
                    month: parseInt(month),
                    year: year ? parseInt(year) : undefined
                })
            })
            navigate('/')
        } catch (err) {
            alert(t('error'))
            console.error(err)
        } finally {
            setLoading(false)
        }
    }

    return (
        <div className="p-4 max-w-md mx-auto">
            <header className="mb-6">
                <Button variant="ghost" size="sm" onClick={() => navigate(-1)} className="mb-2 pl-0">
                    <ArrowLeft className="h-4 w-4 mr-2" /> {t('back')}
                </Button>
                <h1 className="text-2xl font-bold">{t('add')}</h1>
            </header>

            <Card>
                <CardContent className="pt-6">
                    <form onSubmit={handleSubmit} className="space-y-4">
                        <div className="space-y-2">
                            <label className="text-sm font-medium">{t('name')}</label>
                            <input
                                className="flex h-10 w-full rounded-md border border-input bg-background px-3 py-2 text-sm ring-offset-background file:border-0 file:bg-transparent file:text-sm file:font-medium placeholder:text-muted-foreground focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-ring focus-visible:ring-offset-2 disabled:cursor-not-allowed disabled:opacity-50"
                                placeholder="Ali Valiyev"
                                value={name}
                                onChange={e => setName(e.target.value)}
                                required
                            />
                        </div>

                        <div className="grid grid-cols-3 gap-2">
                            <div className="space-y-2">
                                <label className="text-sm font-medium">{t('day')}</label>
                                <input
                                    className="flex h-10 w-full rounded-md border border-input bg-background px-3 py-2 text-sm"
                                    type="number" min="1" max="31"
                                    placeholder="1"
                                    value={day}
                                    onChange={e => setDay(e.target.value)}
                                    required
                                />
                            </div>
                            <div className="space-y-2">
                                <label className="text-sm font-medium">{t('month')}</label>
                                <input
                                    className="flex h-10 w-full rounded-md border border-input bg-background px-3 py-2 text-sm"
                                    type="number" min="1" max="12"
                                    placeholder="12"
                                    value={month}
                                    onChange={e => setMonth(e.target.value)}
                                    required
                                />
                            </div>
                            <div className="space-y-2">
                                <label className="text-sm font-medium">{t('year')}</label>
                                <input
                                    className="flex h-10 w-full rounded-md border border-input bg-background px-3 py-2 text-sm"
                                    type="number" min="1900" max="2100"
                                    placeholder="2000"
                                    value={year}
                                    onChange={e => setYear(e.target.value)}
                                />
                            </div>
                        </div>

                        <Button type="submit" className="w-full" disabled={loading}>
                            {loading ? t('loading') : t('save')}
                        </Button>
                    </form>
                </CardContent>
            </Card>
        </div>
    )
}
