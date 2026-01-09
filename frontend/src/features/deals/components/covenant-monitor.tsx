'use client';

import { useEffect, useState } from 'react';
import { IconAlertTriangle, IconCheck, IconAlertCircle, IconLoader2 } from '@tabler/icons-react';
import { toast } from 'sonner';
import { Button } from '@/components/ui/button';
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/components/ui/card';
import { Input } from '@/components/ui/input';
import { Label } from '@/components/ui/label';
import { Badge } from '@/components/ui/badge';
import { Separator } from '@/components/ui/separator';
import { Skeleton } from '@/components/ui/skeleton';
import {
    Accordion,
    AccordionContent,
    AccordionItem,
    AccordionTrigger
} from '@/components/ui/accordion';
import {
    Alert,
    AlertDescription,
    AlertTitle
} from '@/components/ui/alert';
import api, { ApiError } from '@/lib/api';
import type { CovenantStatus, Deal } from '@/types/deal';

interface CovenantMonitorProps {
    deal: Deal;
}

export function CovenantMonitor({ deal }: CovenantMonitorProps) {
    const [statuses, setStatuses] = useState<CovenantStatus[]>([]);
    const [loading, setLoading] = useState(true);
    const [simulating, setSimulating] = useState(false);
    const [metrics, setMetrics] = useState<Record<string, string>>({});

    useEffect(() => {
        const fetchStatus = async () => {
            try {
                const data = await api.getCovenantStatus(deal.id);
                setStatuses(data);

                // Initialize metrics with covenant names
                const initialMetrics: Record<string, string> = {};
                deal.covenants.forEach((cov) => {
                    initialMetrics[cov.name] = '';
                });
                setMetrics(initialMetrics);
            } catch (error) {
                if (error instanceof ApiError) {
                    toast.error('Failed to load covenant status', { description: error.detail });
                }
            } finally {
                setLoading(false);
            }
        };

        fetchStatus();
    }, [deal.id, deal.covenants]);

    const handleSimulate = async () => {
        setSimulating(true);
        try {
            const numericMetrics: Record<string, number> = {};
            Object.entries(metrics).forEach(([key, value]) => {
                if (value) {
                    numericMetrics[key] = parseFloat(value);
                }
            });

            const results = await api.simulateCovenants(deal.id, { metrics: numericMetrics });
            setStatuses(results);

            const breaches = results.filter((s) => s.status === 'breach').length;
            const warnings = results.filter((s) => s.status === 'warning').length;

            if (breaches > 0) {
                toast.error(`${breaches} covenant breach(es) detected`);
            } else if (warnings > 0) {
                toast.warning(`${warnings} covenant warning(s)`);
            } else {
                toast.success('All covenants compliant');
            }
        } catch (error) {
            if (error instanceof ApiError) {
                toast.error('Simulation failed', { description: error.detail });
            }
        } finally {
            setSimulating(false);
        }
    };

    const getStatusIcon = (status: string) => {
        switch (status) {
            case 'breach':
                return <IconAlertTriangle className="h-5 w-5 text-destructive" />;
            case 'warning':
                return <IconAlertCircle className="h-5 w-5 text-yellow-500" />;
            default:
                return <IconCheck className="h-5 w-5 text-green-500" />;
        }
    };

    const getStatusBadge = (status: string) => {
        switch (status) {
            case 'breach':
                return <Badge variant="destructive">Breach</Badge>;
            case 'warning':
                return <Badge variant="outline" className="border-yellow-500 text-yellow-500">Warning</Badge>;
            default:
                return <Badge variant="outline" className="border-green-500 text-green-500">Compliant</Badge>;
        }
    };

    // Group covenants by type
    const groupedStatuses = statuses.reduce(
        (acc, status) => {
            const type = status.covenant.type;
            if (!acc[type]) acc[type] = [];
            acc[type].push(status);
            return acc;
        },
        {} as Record<string, CovenantStatus[]>
    );

    if (loading) {
        return (
            <Card>
                <CardHeader>
                    <Skeleton className="h-8 w-48" />
                    <Skeleton className="h-4 w-64" />
                </CardHeader>
                <CardContent className="space-y-4">
                    {[...Array(4)].map((_, i) => (
                        <Skeleton key={i} className="h-24 w-full" />
                    ))}
                </CardContent>
            </Card>
        );
    }

    return (
        <div className="space-y-6">
            {/* Simulation Panel */}
            <Card>
                <CardHeader>
                    <CardTitle>Breach Simulation</CardTitle>
                    <CardDescription>
                        Enter financial metrics to simulate covenant compliance
                    </CardDescription>
                </CardHeader>
                <CardContent>
                    <div className="grid grid-cols-2 md:grid-cols-3 gap-4 mb-4">
                        {deal.covenants.map((cov) => (
                            <div key={cov.id} className="space-y-2">
                                <Label htmlFor={cov.id}>{cov.name}</Label>
                                <Input
                                    id={cov.id}
                                    type="number"
                                    step="0.01"
                                    placeholder={`e.g., ${cov.threshold_value || '0.00'}`}
                                    value={metrics[cov.name] || ''}
                                    onChange={(e) =>
                                        setMetrics((prev) => ({ ...prev, [cov.name]: e.target.value }))
                                    }
                                />
                            </div>
                        ))}
                    </div>
                    <Button onClick={handleSimulate} disabled={simulating}>
                        {simulating ? (
                            <>
                                <IconLoader2 className="mr-2 h-4 w-4 animate-spin" />
                                Simulating...
                            </>
                        ) : (
                            'Run Simulation'
                        )}
                    </Button>
                </CardContent>
            </Card>

            {/* Covenant Status Dashboard */}
            <Card>
                <CardHeader>
                    <CardTitle>Covenant Dashboard</CardTitle>
                    <CardDescription>
                        Monitor covenant compliance and upcoming test dates
                    </CardDescription>
                </CardHeader>
                <CardContent>
                    {Object.entries(groupedStatuses).map(([type, typeStatuses]) => (
                        <div key={type} className="mb-6 last:mb-0">
                            <h3 className="text-lg font-semibold capitalize mb-3">{type} Covenants</h3>
                            <Accordion type="multiple" className="space-y-2">
                                {typeStatuses.map((status) => (
                                    <AccordionItem
                                        key={status.covenant.id}
                                        value={status.covenant.id}
                                        className="border rounded-lg px-4"
                                    >
                                        <AccordionTrigger className="hover:no-underline">
                                            <div className="flex items-center gap-3 flex-1">
                                                {getStatusIcon(status.status)}
                                                <span className="font-medium">{status.covenant.name}</span>
                                                <div className="ml-auto flex items-center gap-3">
                                                    {status.days_until_test !== null && (
                                                        <span className="text-sm text-muted-foreground">
                                                            {status.days_until_test > 0
                                                                ? `${status.days_until_test} days until test`
                                                                : status.days_until_test === 0
                                                                    ? 'Test today'
                                                                    : `${Math.abs(status.days_until_test)} days overdue`}
                                                        </span>
                                                    )}
                                                    {getStatusBadge(status.status)}
                                                </div>
                                            </div>
                                        </AccordionTrigger>
                                        <AccordionContent>
                                            <div className="pt-2 space-y-3">
                                                <div className="grid grid-cols-2 gap-4 text-sm">
                                                    <div>
                                                        <span className="text-muted-foreground">Threshold:</span>{' '}
                                                        <span className="font-mono">
                                                            {status.covenant.threshold_operator} {status.covenant.threshold_value}
                                                        </span>
                                                    </div>
                                                    <div>
                                                        <span className="text-muted-foreground">Frequency:</span>{' '}
                                                        <span className="capitalize">{status.covenant.test_frequency || 'N/A'}</span>
                                                    </div>
                                                    {status.simulated_value !== null && (
                                                        <div>
                                                            <span className="text-muted-foreground">Simulated Value:</span>{' '}
                                                            <span className="font-mono">{status.simulated_value}</span>
                                                        </div>
                                                    )}
                                                    <div>
                                                        <span className="text-muted-foreground">Cure Period:</span>{' '}
                                                        <span>{status.covenant.cure_period_days} days</span>
                                                    </div>
                                                </div>

                                                {status.status !== 'compliant' && status.remediation_steps.length > 0 && (
                                                    <Alert variant={status.status === 'breach' ? 'destructive' : 'default'}>
                                                        <IconAlertTriangle className="h-4 w-4" />
                                                        <AlertTitle>Suggested Remediation</AlertTitle>
                                                        <AlertDescription>
                                                            <ul className="list-disc list-inside mt-2 space-y-1">
                                                                {status.remediation_steps.map((step, idx) => (
                                                                    <li key={idx}>{step}</li>
                                                                ))}
                                                            </ul>
                                                        </AlertDescription>
                                                    </Alert>
                                                )}
                                            </div>
                                        </AccordionContent>
                                    </AccordionItem>
                                ))}
                            </Accordion>
                        </div>
                    ))}

                    {statuses.length === 0 && (
                        <p className="text-muted-foreground text-center py-8">
                            No covenants found for this deal
                        </p>
                    )}
                </CardContent>
            </Card>
        </div>
    );
}
