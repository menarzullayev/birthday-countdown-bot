import { useEffect, useState } from 'react'
import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card'
import { fetchAPI, type Birthday } from '@/lib/api'
import { Button } from '@/components/ui/button'
import { useNavigate }
    from 'react-router-dom'
import { ArrowLeft } from 'lucide-react'
import { useTranslation } from '@/lib/i18n'

type Milestone = {
    type: string
    value: number
    date: string
    diff_days: number
}

export default function Milestones() {
    const navigate = useNavigate()
    const { t } = useTranslation()
    const [birthdays, setBirthdays] = useState<Birthday[]>([])
    const [selectedId, setSelectedId] = useState<string>('')
    const [milestones, setMilestones] = useState<Milestone[]>([])
    const [loading, setLoading] = useState(false)

    // Fetch birthdays on load
    useEffect(() => {
        fetchAPI('/birthdays').then(data => {
            setBirthdays(data.birthdays.filter((b: Birthday) => b.year))
            if (data.birthdays.length > 0) {
                // Select first one with year
                const first = data.birthdays.find((b: Birthday) => b.year)
                if (first) setSelectedId(String(first.id))
            }
        })
    }, [])

    // Fetch milestones when selection changes
    useEffect(() => {
        if (!selectedId) return
        setLoading(true)
        fetchAPI(`/milestones?person_id=${selectedId}`)
            .then(data => setMilestones(data.milestones || []))
            .catch(console.error)
            .finally(() => setLoading(false))
    }, [selectedId])

    return (
        <div className="p-4 max-w-md mx-auto space-y-4">
            <header className="mb-4">
                <Button variant="ghost" size="sm" onClick={() => navigate(-1)} className="pl-0">
                    <ArrowLeft className="h-4 w-4 mr-2" /> {t('back')}
                </Button>
                <h1 className="text-2xl font-bold mt-2">🚀 {t('milestones')}</h1>
            </header>

            {/* Person Selector */}
            <div className="flex gap-2 overflow-x-auto pb-2">
                {birthdays.map(b => (
                    <Button
                        key={b.id}
                        variant={selectedId === String(b.id) ? "default" : "outline"}
                        size="sm"
                        onClick={() => setSelectedId(String(b.id))}
                    >
                        {b.name}
                    </Button>
                ))}
            </div>

            {loading ? (
                <div>{t('loading')}</div>
            ) : (
                <div className="space-y-3">
                    {milestones.map((m, idx) => (
                        <Card key={idx} className={m.diff_days === 0 ? "border-primary bg-primary/5" : ""}>
                            <CardHeader className="p-4 py-3">
                                <CardTitle className="text-base flex justify-between">
                                    <span>{m.value.toLocaleString()} {m.type}</span>
                                    <span className="text-sm font-normal text-muted-foreground">
                                        {new Date(m.date).toLocaleDateString()}
                                    </span>
                                </CardTitle>
                            </CardHeader>
                            <CardContent className="p-4 pt-0 text-sm text-muted-foreground">
                                {m.diff_days === 0 ? "🎉 HAPPENING TODAY!" :
                                    m.diff_days > 0 ? `In ${m.diff_days} days` : `Passed`}
                            </CardContent>
                        </Card>
                    ))}
                    {milestones.length === 0 && selectedId && (
                        <p className="text-center text-muted-foreground">No upcoming milestones found.</p>
                    )}
                </div>
            )}
        </div>
    )
}
