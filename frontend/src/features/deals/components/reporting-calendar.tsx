'use client';

import { useMemo } from 'react';
import { format, isAfter, isBefore, addDays, startOfMonth, endOfMonth, eachDayOfInterval } from 'date-fns';
import { IconCalendarEvent, IconAlertCircle, IconCheck } from '@tabler/icons-react';
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/components/ui/card';
import { Badge } from '@/components/ui/badge';
import { ScrollArea } from '@/components/ui/scroll-area';
import type { ReportingDate } from '@/types/deal';

interface ReportingCalendarProps {
    reportingDates: ReportingDate[];
}

export function ReportingCalendar({ reportingDates }: ReportingCalendarProps) {
    const today = new Date();

    const sortedDates = useMemo(() => {
        return [...reportingDates]
            .map((rd) => ({
                ...rd,
                dateObj: new Date(rd.due_date),
                isPast: isBefore(new Date(rd.due_date), today),
                isUpcoming: isAfter(new Date(rd.due_date), today) && isBefore(new Date(rd.due_date), addDays(today, 30)),
                daysUntil: Math.ceil((new Date(rd.due_date).getTime() - today.getTime()) / (1000 * 60 * 60 * 24))
            }))
            .sort((a, b) => a.dateObj.getTime() - b.dateObj.getTime());
    }, [reportingDates, today]);

    const upcomingDates = sortedDates.filter((d) => !d.isPast);
    const pastDates = sortedDates.filter((d) => d.isPast).slice(-5).reverse();

    const getStatusBadge = (item: typeof sortedDates[0]) => {
        if (item.isPast) {
            return <Badge variant="secondary">Completed</Badge>;
        }
        if (item.daysUntil <= 7) {
            return <Badge variant="destructive">Due Soon</Badge>;
        }
        if (item.daysUntil <= 30) {
            return <Badge variant="outline" className="border-yellow-500 text-yellow-600">Upcoming</Badge>;
        }
        return <Badge variant="outline">Scheduled</Badge>;
    };

    const getIcon = (item: typeof sortedDates[0]) => {
        if (item.isPast) {
            return <IconCheck className="h-4 w-4 text-green-500" />;
        }
        if (item.daysUntil <= 7) {
            return <IconAlertCircle className="h-4 w-4 text-red-500" />;
        }
        return <IconCalendarEvent className="h-4 w-4 text-muted-foreground" />;
    };

    return (
        <Card>
            <CardHeader>
                <CardTitle>Reporting Calendar</CardTitle>
                <CardDescription>Upcoming compliance and reporting deadlines</CardDescription>
            </CardHeader>
            <CardContent>
                {reportingDates.length === 0 ? (
                    <p className="text-center text-muted-foreground py-8">
                        No reporting dates found
                    </p>
                ) : (
                    <div className="space-y-6">
                        {/* Upcoming */}
                        <div>
                            <h4 className="text-sm font-medium mb-3">Upcoming Deadlines</h4>
                            <ScrollArea className="h-64">
                                <div className="space-y-3">
                                    {upcomingDates.length === 0 ? (
                                        <p className="text-sm text-muted-foreground">No upcoming deadlines</p>
                                    ) : (
                                        upcomingDates.map((item) => (
                                            <div
                                                key={item.id}
                                                className={`flex items-start gap-3 p-3 rounded-lg border ${item.daysUntil <= 7
                                                        ? 'border-red-200 bg-red-50 dark:border-red-900 dark:bg-red-950'
                                                        : item.daysUntil <= 30
                                                            ? 'border-yellow-200 bg-yellow-50 dark:border-yellow-900 dark:bg-yellow-950'
                                                            : 'border-border'
                                                    }`}
                                            >
                                                {getIcon(item)}
                                                <div className="flex-1 min-w-0">
                                                    <p className="font-medium text-sm">{item.report_type}</p>
                                                    <p className="text-xs text-muted-foreground">
                                                        {format(item.dateObj, 'EEEE, MMMM d, yyyy')}
                                                    </p>
                                                    {item.frequency && (
                                                        <p className="text-xs text-muted-foreground capitalize">
                                                            {item.frequency}
                                                        </p>
                                                    )}
                                                </div>
                                                <div className="text-right">
                                                    {getStatusBadge(item)}
                                                    <p className="text-xs text-muted-foreground mt-1">
                                                        {item.daysUntil === 0
                                                            ? 'Due today'
                                                            : item.daysUntil === 1
                                                                ? 'Due tomorrow'
                                                                : `${item.daysUntil} days`}
                                                    </p>
                                                </div>
                                            </div>
                                        ))
                                    )}
                                </div>
                            </ScrollArea>
                        </div>

                        {/* Past (completed) */}
                        {pastDates.length > 0 && (
                            <div>
                                <h4 className="text-sm font-medium mb-3 text-muted-foreground">Recently Completed</h4>
                                <div className="space-y-2">
                                    {pastDates.map((item) => (
                                        <div
                                            key={item.id}
                                            className="flex items-center gap-3 p-2 rounded-lg opacity-60"
                                        >
                                            {getIcon(item)}
                                            <div className="flex-1 min-w-0">
                                                <p className="text-sm">{item.report_type}</p>
                                            </div>
                                            <p className="text-xs text-muted-foreground">
                                                {format(item.dateObj, 'MMM d')}
                                            </p>
                                        </div>
                                    ))}
                                </div>
                            </div>
                        )}
                    </div>
                )}
            </CardContent>
        </Card>
    );
}
