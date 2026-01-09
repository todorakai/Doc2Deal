'use client';

import { useEffect, useState } from 'react';
import { useParams } from 'next/navigation';
import { IconArrowLeft, IconLoader2 } from '@tabler/icons-react';
import Link from 'next/link';
import { toast } from 'sonner';
import { Button } from '@/components/ui/button';
import { Tabs, TabsContent, TabsList, TabsTrigger } from '@/components/ui/tabs';
import { Skeleton } from '@/components/ui/skeleton';
import { TermSheet } from '@/features/deals/components/term-sheet';
import { CovenantMonitor } from '@/features/deals/components/covenant-monitor';
import { TradePackExport } from '@/features/deals/components/trade-pack-export';
import api, { ApiError } from '@/lib/api';
import type { Deal } from '@/types/deal';

export default function DealDetailPage() {
    const params = useParams();
    const dealId = params.id as string;
    const [deal, setDeal] = useState<Deal | null>(null);
    const [loading, setLoading] = useState(true);

    useEffect(() => {
        const fetchDeal = async () => {
            try {
                const data = await api.getDeal(dealId);
                setDeal(data);
            } catch (error) {
                if (error instanceof ApiError) {
                    toast.error('Failed to load deal', { description: error.detail });
                }
            } finally {
                setLoading(false);
            }
        };

        fetchDeal();
    }, [dealId]);

    if (loading) {
        return (
            <div className="container mx-auto py-6 space-y-6">
                <Skeleton className="h-10 w-48" />
                <Skeleton className="h-[600px] w-full" />
            </div>
        );
    }

    if (!deal) {
        return (
            <div className="container mx-auto py-6">
                <div className="text-center py-12">
                    <p className="text-muted-foreground mb-4">Deal not found</p>
                    <Link href="/dashboard/deals">
                        <Button variant="outline">
                            <IconArrowLeft className="mr-2 h-4 w-4" />
                            Back to Deals
                        </Button>
                    </Link>
                </div>
            </div>
        );
    }

    const formatAmount = (amount: number, currency: string) => {
        return new Intl.NumberFormat('en-US', {
            style: 'currency',
            currency: currency,
            minimumFractionDigits: 0,
            maximumFractionDigits: 0
        }).format(amount);
    };

    return (
        <div className="container mx-auto py-6 space-y-6">
            {/* Header */}
            <div className="flex items-center justify-between">
                <div className="flex items-center gap-4">
                    <Link href="/dashboard/deals">
                        <Button variant="ghost" size="icon">
                            <IconArrowLeft className="h-4 w-4" />
                        </Button>
                    </Link>
                    <div>
                        <h1 className="text-2xl font-bold">{deal.borrower_name}</h1>
                        <p className="text-muted-foreground">
                            {deal.facility_type || 'Loan Facility'} • {formatAmount(deal.loan_amount, deal.currency)}
                        </p>
                    </div>
                </div>
            </div>

            {/* Tabs */}
            <Tabs defaultValue="term-sheet" className="w-full">
                <TabsList className="grid w-full grid-cols-3 max-w-md">
                    <TabsTrigger value="term-sheet">Term Sheet</TabsTrigger>
                    <TabsTrigger value="covenants">Covenants</TabsTrigger>
                    <TabsTrigger value="export">Export</TabsTrigger>
                </TabsList>
                <TabsContent value="term-sheet" className="mt-6">
                    <TermSheet dealId={deal.id} />
                </TabsContent>
                <TabsContent value="covenants" className="mt-6">
                    <CovenantMonitor deal={deal} />
                </TabsContent>
                <TabsContent value="export" className="mt-6">
                    <TradePackExport deal={deal} />
                </TabsContent>
            </Tabs>
        </div>
    );
}
