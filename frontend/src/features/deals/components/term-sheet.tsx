'use client';

import { useEffect, useState } from 'react';
import { IconDownload, IconLoader2 } from '@tabler/icons-react';
import { toast } from 'sonner';
import { Button } from '@/components/ui/button';
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/components/ui/card';
import { Separator } from '@/components/ui/separator';
import { Skeleton } from '@/components/ui/skeleton';
import {
    Table,
    TableBody,
    TableCell,
    TableHead,
    TableHeader,
    TableRow
} from '@/components/ui/table';
import api, { ApiError } from '@/lib/api';
import type { TermSheet as TermSheetType } from '@/types/deal';

interface TermSheetProps {
    dealId: string;
}

export function TermSheet({ dealId }: TermSheetProps) {
    const [termSheet, setTermSheet] = useState<TermSheetType | null>(null);
    const [loading, setLoading] = useState(true);
    const [exporting, setExporting] = useState(false);

    useEffect(() => {
        const fetchTermSheet = async () => {
            try {
                const data = await api.getTermSheet(dealId);
                setTermSheet(data);
            } catch (error) {
                if (error instanceof ApiError) {
                    toast.error('Failed to load term sheet', { description: error.detail });
                }
            } finally {
                setLoading(false);
            }
        };

        fetchTermSheet();
    }, [dealId]);

    const handleExportPdf = async () => {
        setExporting(true);
        try {
            const url = api.getPdfDownloadUrl(dealId);
            window.open(url, '_blank');
            toast.success('PDF download started');
        } catch (error) {
            toast.error('Failed to export PDF');
        } finally {
            setExporting(false);
        }
    };

    if (loading) {
        return (
            <Card>
                <CardHeader>
                    <Skeleton className="h-8 w-48" />
                    <Skeleton className="h-4 w-64" />
                </CardHeader>
                <CardContent className="space-y-4">
                    {[...Array(6)].map((_, i) => (
                        <Skeleton key={i} className="h-12 w-full" />
                    ))}
                </CardContent>
            </Card>
        );
    }

    if (!termSheet) {
        return (
            <Card>
                <CardContent className="py-12 text-center">
                    <p className="text-muted-foreground">Failed to load term sheet</p>
                </CardContent>
            </Card>
        );
    }

    return (
        <Card>
            <CardHeader>
                <div className="flex items-center justify-between">
                    <div>
                        <CardTitle>Commercial Term Sheet</CardTitle>
                        <CardDescription>{termSheet.borrower_name}</CardDescription>
                    </div>
                    <Button onClick={handleExportPdf} disabled={exporting}>
                        {exporting ? (
                            <IconLoader2 className="mr-2 h-4 w-4 animate-spin" />
                        ) : (
                            <IconDownload className="mr-2 h-4 w-4" />
                        )}
                        Export PDF
                    </Button>
                </div>
            </CardHeader>
            <CardContent className="space-y-6">
                {/* Deal Summary */}
                <div>
                    <h3 className="text-lg font-semibold mb-3">Deal Summary</h3>
                    <div className="grid grid-cols-2 gap-4">
                        <InfoRow label="Facility Type" value={termSheet.facility_type || 'N/A'} />
                        <InfoRow label="Facility Amount" value={termSheet.loan_amount} highlight />
                        <InfoRow label="Currency" value={termSheet.currency} />
                        <InfoRow label="Base Rate" value={termSheet.base_rate} />
                        <InfoRow label="Margin" value={termSheet.margin} />
                        <InfoRow label="All-in Rate" value={termSheet.all_in_rate || 'N/A'} />
                    </div>
                </div>

                <Separator />

                {/* Key Dates */}
                <div>
                    <h3 className="text-lg font-semibold mb-3">Key Dates</h3>
                    <div className="grid grid-cols-3 gap-4">
                        <InfoRow label="Signing Date" value={termSheet.signing_date || 'N/A'} />
                        <InfoRow label="Availability Date" value={termSheet.availability_date || 'N/A'} />
                        <InfoRow label="Maturity Date" value={termSheet.maturity_date || 'N/A'} highlight />
                    </div>
                </div>

                <Separator />

                {/* Covenants */}
                <div>
                    <h3 className="text-lg font-semibold mb-3">Financial Covenants</h3>
                    {termSheet.covenants_summary.length > 0 ? (
                        <Table>
                            <TableHeader>
                                <TableRow>
                                    <TableHead>Covenant</TableHead>
                                    <TableHead>Type</TableHead>
                                    <TableHead>Threshold</TableHead>
                                    <TableHead>Frequency</TableHead>
                                </TableRow>
                            </TableHeader>
                            <TableBody>
                                {termSheet.covenants_summary.map((cov, idx) => (
                                    <TableRow key={idx}>
                                        <TableCell className="font-medium">{cov.name}</TableCell>
                                        <TableCell className="capitalize">{cov.type}</TableCell>
                                        <TableCell className="font-mono">{cov.threshold}</TableCell>
                                        <TableCell className="capitalize">{cov.frequency}</TableCell>
                                    </TableRow>
                                ))}
                            </TableBody>
                        </Table>
                    ) : (
                        <p className="text-muted-foreground text-sm">No covenants extracted</p>
                    )}
                </div>

                <Separator />

                {/* Reporting Requirements */}
                <div>
                    <h3 className="text-lg font-semibold mb-3">Reporting Requirements</h3>
                    {termSheet.reporting_summary.length > 0 ? (
                        <Table>
                            <TableHeader>
                                <TableRow>
                                    <TableHead>Report Type</TableHead>
                                    <TableHead>Due Date</TableHead>
                                    <TableHead>Frequency</TableHead>
                                </TableRow>
                            </TableHeader>
                            <TableBody>
                                {termSheet.reporting_summary.map((rep, idx) => (
                                    <TableRow key={idx}>
                                        <TableCell className="font-medium">{rep.type}</TableCell>
                                        <TableCell>{rep.due_date}</TableCell>
                                        <TableCell className="capitalize">{rep.frequency}</TableCell>
                                    </TableRow>
                                ))}
                            </TableBody>
                        </Table>
                    ) : (
                        <p className="text-muted-foreground text-sm">No reporting requirements extracted</p>
                    )}
                </div>
            </CardContent>
        </Card>
    );
}

function InfoRow({
    label,
    value,
    highlight = false
}: {
    label: string;
    value: string;
    highlight?: boolean;
}) {
    return (
        <div className="flex flex-col">
            <span className="text-sm text-muted-foreground">{label}</span>
            <span className={highlight ? 'text-lg font-semibold' : 'font-medium'}>{value}</span>
        </div>
    );
}
