'use client';

import { useState } from 'react';
import { IconFileTypeCsv, IconFileTypePdf, IconDownload, IconLoader2 } from '@tabler/icons-react';
import { toast } from 'sonner';
import { Button } from '@/components/ui/button';
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/components/ui/card';
import api from '@/lib/api';
import type { Deal } from '@/types/deal';

interface TradePackExportProps {
    deal: Deal;
}

export function TradePackExport({ deal }: TradePackExportProps) {
    const [exportingCsv, setExportingCsv] = useState(false);
    const [exportingPdf, setExportingPdf] = useState(false);

    const handleExportCsv = async () => {
        setExportingCsv(true);
        try {
            const url = api.getCsvDownloadUrl(deal.id);
            window.open(url, '_blank');
            toast.success('CSV download started');
        } catch (error) {
            toast.error('Failed to export CSV');
        } finally {
            setExportingCsv(false);
        }
    };

    const handleExportPdf = async () => {
        setExportingPdf(true);
        try {
            const url = api.getPdfDownloadUrl(deal.id);
            window.open(url, '_blank');
            toast.success('PDF download started');
        } catch (error) {
            toast.error('Failed to export PDF');
        } finally {
            setExportingPdf(false);
        }
    };

    const formatAmount = (amount: number, currency: string) => {
        return new Intl.NumberFormat('en-US', {
            style: 'currency',
            currency: currency,
            minimumFractionDigits: 0,
            maximumFractionDigits: 0
        }).format(amount);
    };

    return (
        <Card>
            <CardHeader>
                <CardTitle>Trade Pack Export</CardTitle>
                <CardDescription>
                    Generate standardized trade pack documents for secondary trading and settlement
                </CardDescription>
            </CardHeader>
            <CardContent className="space-y-6">
                {/* Deal Summary */}
                <div className="bg-muted rounded-lg p-4">
                    <h3 className="font-semibold mb-2">Export Summary</h3>
                    <div className="grid grid-cols-2 gap-2 text-sm">
                        <div>
                            <span className="text-muted-foreground">Borrower:</span>{' '}
                            <span className="font-medium">{deal.borrower_name}</span>
                        </div>
                        <div>
                            <span className="text-muted-foreground">Facility:</span>{' '}
                            <span className="font-medium">{deal.facility_type || 'N/A'}</span>
                        </div>
                        <div>
                            <span className="text-muted-foreground">Amount:</span>{' '}
                            <span className="font-medium">{formatAmount(deal.loan_amount, deal.currency)}</span>
                        </div>
                        <div>
                            <span className="text-muted-foreground">Covenants:</span>{' '}
                            <span className="font-medium">{deal.covenants.length}</span>
                        </div>
                    </div>
                </div>

                {/* Export Options */}
                <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                    {/* CSV Export */}
                    <Card className="border-2">
                        <CardContent className="pt-6">
                            <div className="flex flex-col items-center text-center space-y-4">
                                <div className="p-3 bg-green-100 dark:bg-green-900/20 rounded-full">
                                    <IconFileTypeCsv className="h-8 w-8 text-green-600 dark:text-green-400" />
                                </div>
                                <div>
                                    <h4 className="font-semibold">CSV Data Export</h4>
                                    <p className="text-sm text-muted-foreground mt-1">
                                        Structured deal data for import into trading systems
                                    </p>
                                </div>
                                <ul className="text-xs text-muted-foreground space-y-1">
                                    <li>• Deal terms and pricing</li>
                                    <li>• Covenant summary</li>
                                    <li>• Key dates</li>
                                </ul>
                                <Button
                                    onClick={handleExportCsv}
                                    disabled={exportingCsv}
                                    className="w-full"
                                    variant="outline"
                                >
                                    {exportingCsv ? (
                                        <IconLoader2 className="mr-2 h-4 w-4 animate-spin" />
                                    ) : (
                                        <IconDownload className="mr-2 h-4 w-4" />
                                    )}
                                    Download CSV
                                </Button>
                            </div>
                        </CardContent>
                    </Card>

                    {/* PDF Export */}
                    <Card className="border-2">
                        <CardContent className="pt-6">
                            <div className="flex flex-col items-center text-center space-y-4">
                                <div className="p-3 bg-red-100 dark:bg-red-900/20 rounded-full">
                                    <IconFileTypePdf className="h-8 w-8 text-red-600 dark:text-red-400" />
                                </div>
                                <div>
                                    <h4 className="font-semibold">PDF Term Sheet</h4>
                                    <p className="text-sm text-muted-foreground mt-1">
                                        Professional summary document for distribution
                                    </p>
                                </div>
                                <ul className="text-xs text-muted-foreground space-y-1">
                                    <li>• Commercial term sheet</li>
                                    <li>• Covenant details</li>
                                    <li>• Reporting requirements</li>
                                </ul>
                                <Button
                                    onClick={handleExportPdf}
                                    disabled={exportingPdf}
                                    className="w-full"
                                    variant="outline"
                                >
                                    {exportingPdf ? (
                                        <IconLoader2 className="mr-2 h-4 w-4 animate-spin" />
                                    ) : (
                                        <IconDownload className="mr-2 h-4 w-4" />
                                    )}
                                    Download PDF
                                </Button>
                            </div>
                        </CardContent>
                    </Card>
                </div>

                {/* Info */}
                <p className="text-xs text-muted-foreground text-center">
                    Trade pack exports follow LMA standard formatting for secondary loan trading
                </p>
            </CardContent>
        </Card>
    );
}
