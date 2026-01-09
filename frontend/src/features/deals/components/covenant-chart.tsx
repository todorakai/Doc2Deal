'use client';

import { useMemo } from 'react';
import {
    BarChart,
    Bar,
    XAxis,
    YAxis,
    CartesianGrid,
    Tooltip,
    ResponsiveContainer,
    Cell,
    ReferenceLine
} from 'recharts';
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/components/ui/card';
import type { CovenantStatus } from '@/types/deal';

interface CovenantChartProps {
    covenantStatuses: CovenantStatus[];
}

export function CovenantChart({ covenantStatuses }: CovenantChartProps) {
    const chartData = useMemo(() => {
        return covenantStatuses
            .filter((cs) => cs.covenant.threshold_value !== null && cs.simulated_value !== null)
            .map((cs) => {
                const threshold = Number(cs.covenant.threshold_value);
                const value = Number(cs.simulated_value);
                const isGte = cs.covenant.threshold_operator === 'gte';

                // Calculate percentage of threshold
                const percentage = isGte
                    ? (value / threshold) * 100
                    : (threshold / value) * 100;

                return {
                    name: cs.covenant.name.length > 20
                        ? cs.covenant.name.substring(0, 17) + '...'
                        : cs.covenant.name,
                    fullName: cs.covenant.name,
                    value: value,
                    threshold: threshold,
                    percentage: Math.min(percentage, 150), // Cap at 150%
                    status: cs.status,
                    operator: cs.covenant.threshold_operator
                };
            });
    }, [covenantStatuses]);

    const getBarColor = (status: string) => {
        switch (status) {
            case 'breach':
                return '#ef4444'; // red-500
            case 'warning':
                return '#f59e0b'; // amber-500
            default:
                return '#22c55e'; // green-500
        }
    };

    if (chartData.length === 0) {
        return (
            <Card>
                <CardHeader>
                    <CardTitle>Covenant Performance</CardTitle>
                    <CardDescription>Run a simulation to see covenant performance</CardDescription>
                </CardHeader>
                <CardContent className="h-64 flex items-center justify-center">
                    <p className="text-muted-foreground">No simulation data available</p>
                </CardContent>
            </Card>
        );
    }

    return (
        <Card>
            <CardHeader>
                <CardTitle>Covenant Performance</CardTitle>
                <CardDescription>
                    Current values vs thresholds (100% = at threshold)
                </CardDescription>
            </CardHeader>
            <CardContent>
                <div className="h-64">
                    <ResponsiveContainer width="100%" height="100%">
                        <BarChart
                            data={chartData}
                            layout="vertical"
                            margin={{ top: 5, right: 30, left: 20, bottom: 5 }}
                        >
                            <CartesianGrid strokeDasharray="3 3" horizontal={true} vertical={false} />
                            <XAxis
                                type="number"
                                domain={[0, 150]}
                                tickFormatter={(value) => `${value}%`}
                            />
                            <YAxis
                                type="category"
                                dataKey="name"
                                width={100}
                                tick={{ fontSize: 12 }}
                            />
                            <Tooltip
                                content={({ active, payload }) => {
                                    if (active && payload && payload.length) {
                                        const data = payload[0].payload;
                                        return (
                                            <div className="bg-background border rounded-lg shadow-lg p-3">
                                                <p className="font-medium">{data.fullName}</p>
                                                <p className="text-sm text-muted-foreground">
                                                    Value: {data.value.toFixed(2)}
                                                </p>
                                                <p className="text-sm text-muted-foreground">
                                                    Threshold: {data.operator} {data.threshold}
                                                </p>
                                                <p className="text-sm font-medium mt-1" style={{ color: getBarColor(data.status) }}>
                                                    {data.status.charAt(0).toUpperCase() + data.status.slice(1)}
                                                </p>
                                            </div>
                                        );
                                    }
                                    return null;
                                }}
                            />
                            <ReferenceLine x={100} stroke="#888" strokeDasharray="5 5" label="Threshold" />
                            <Bar dataKey="percentage" radius={[0, 4, 4, 0]}>
                                {chartData.map((entry, index) => (
                                    <Cell key={`cell-${index}`} fill={getBarColor(entry.status)} />
                                ))}
                            </Bar>
                        </BarChart>
                    </ResponsiveContainer>
                </div>
                <div className="flex items-center justify-center gap-6 mt-4">
                    <div className="flex items-center gap-2">
                        <div className="w-3 h-3 rounded-full bg-green-500" />
                        <span className="text-sm text-muted-foreground">Compliant</span>
                    </div>
                    <div className="flex items-center gap-2">
                        <div className="w-3 h-3 rounded-full bg-amber-500" />
                        <span className="text-sm text-muted-foreground">Warning</span>
                    </div>
                    <div className="flex items-center gap-2">
                        <div className="w-3 h-3 rounded-full bg-red-500" />
                        <span className="text-sm text-muted-foreground">Breach</span>
                    </div>
                </div>
            </CardContent>
        </Card>
    );
}
