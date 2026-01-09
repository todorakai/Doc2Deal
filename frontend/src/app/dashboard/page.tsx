'use client';

import { useEffect, useState } from 'react';
import { useRouter } from 'next/navigation';
import {
  IconFileText,
  IconCurrencyDollar,
  IconUpload,
  IconArrowRight,
  IconAlertTriangle
} from '@tabler/icons-react';
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/components/ui/card';
import { Button } from '@/components/ui/button';
import { Badge } from '@/components/ui/badge';
import { Skeleton } from '@/components/ui/skeleton';
import api from '@/lib/api';
import type { DealSummary } from '@/types/deal';
import { formatDistanceToNow } from 'date-fns';

export default function DashboardPage() {
  const router = useRouter();
  const [deals, setDeals] = useState<DealSummary[]>([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    const fetchDeals = async () => {
      try {
        const data = await api.listDeals();
        setDeals(data);
      } catch (error) {
        console.error('Failed to fetch deals:', error);
      } finally {
        setLoading(false);
      }
    };
    fetchDeals();
  }, []);

  const totalExposure = deals.reduce((sum, deal) => {
    const usdAmount = deal.currency === 'USD' ? deal.loan_amount :
      deal.currency === 'EUR' ? deal.loan_amount * 1.08 :
        deal.currency === 'GBP' ? deal.loan_amount * 1.27 : deal.loan_amount;
    return sum + usdAmount;
  }, 0);

  const formatCurrency = (amount: number) => {
    return new Intl.NumberFormat('en-US', {
      style: 'currency',
      currency: 'USD',
      notation: 'compact',
      maximumFractionDigits: 1
    }).format(amount);
  };

  const formatAmount = (amount: number, currency: string) => {
    return new Intl.NumberFormat('en-US', {
      style: 'currency',
      currency,
      notation: 'compact',
      maximumFractionDigits: 1
    }).format(amount);
  };

  if (loading) {
    return (
      <div className="p-6 space-y-6">
        <Skeleton className="h-10 w-64" />
        <div className="grid gap-4 md:grid-cols-3">
          <Skeleton className="h-32" />
          <Skeleton className="h-32" />
          <Skeleton className="h-32" />
        </div>
        <Skeleton className="h-64" />
      </div>
    );
  }

  return (
    <div className="p-6 space-y-6">
      {/* Header */}
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-3xl font-bold">Doc2Deal</h1>
          <p className="text-muted-foreground">Loan Agreement → Structured Deal + Covenant Monitor</p>
        </div>
        <Button onClick={() => router.push('/dashboard/deals/upload')}>
          <IconUpload className="mr-2 h-4 w-4" />
          Upload Document
        </Button>
      </div>

      {/* Stats */}
      <div className="grid gap-4 md:grid-cols-3">
        <Card>
          <CardHeader className="flex flex-row items-center justify-between pb-2">
            <CardTitle className="text-sm font-medium">Total Deals</CardTitle>
            <IconFileText className="h-4 w-4 text-muted-foreground" />
          </CardHeader>
          <CardContent>
            <div className="text-2xl font-bold">{deals.length}</div>
            <p className="text-xs text-muted-foreground">
              {deals.filter(d => d.status === 'active').length} active
            </p>
          </CardContent>
        </Card>

        <Card>
          <CardHeader className="flex flex-row items-center justify-between pb-2">
            <CardTitle className="text-sm font-medium">Total Exposure</CardTitle>
            <IconCurrencyDollar className="h-4 w-4 text-muted-foreground" />
          </CardHeader>
          <CardContent>
            <div className="text-2xl font-bold">{formatCurrency(totalExposure)}</div>
            <p className="text-xs text-muted-foreground">USD equivalent</p>
          </CardContent>
        </Card>

        <Card>
          <CardHeader className="flex flex-row items-center justify-between pb-2">
            <CardTitle className="text-sm font-medium">Covenant Tests</CardTitle>
            <IconAlertTriangle className="h-4 w-4 text-muted-foreground" />
          </CardHeader>
          <CardContent>
            <div className="text-2xl font-bold">{deals.length * 3}</div>
            <p className="text-xs text-muted-foreground">Next 30 days</p>
          </CardContent>
        </Card>
      </div>

      {/* Recent Deals */}
      <Card>
        <CardHeader>
          <div className="flex items-center justify-between">
            <div>
              <CardTitle>Recent Deals</CardTitle>
              <CardDescription>Your latest loan agreements</CardDescription>
            </div>
            <Button variant="ghost" onClick={() => router.push('/dashboard/deals')}>
              View All
              <IconArrowRight className="ml-2 h-4 w-4" />
            </Button>
          </div>
        </CardHeader>
        <CardContent>
          {deals.length === 0 ? (
            <div className="text-center py-12">
              <IconFileText className="mx-auto h-12 w-12 text-muted-foreground mb-4" />
              <h3 className="text-lg font-medium mb-2">No deals yet</h3>
              <p className="text-muted-foreground mb-4">
                Upload your first loan document to get started
              </p>
              <Button onClick={() => router.push('/dashboard/deals/upload')}>
                <IconUpload className="mr-2 h-4 w-4" />
                Upload Document
              </Button>
            </div>
          ) : (
            <div className="space-y-3">
              {deals.slice(0, 5).map((deal) => (
                <div
                  key={deal.id}
                  className="flex items-center justify-between p-4 rounded-lg border hover:bg-muted cursor-pointer transition-colors"
                  onClick={() => router.push(`/dashboard/deals/${deal.id}`)}
                >
                  <div className="flex-1 min-w-0">
                    <p className="font-medium truncate">{deal.borrower_name}</p>
                    <p className="text-sm text-muted-foreground">
                      {deal.facility_type || 'Loan Facility'}
                    </p>
                  </div>
                  <div className="text-right ml-4">
                    <p className="font-mono font-medium">
                      {formatAmount(deal.loan_amount, deal.currency)}
                    </p>
                    <div className="flex items-center gap-2 justify-end">
                      <Badge variant="secondary">{deal.currency}</Badge>
                      <span className="text-xs text-muted-foreground">
                        {formatDistanceToNow(new Date(deal.created_at), { addSuffix: true })}
                      </span>
                    </div>
                  </div>
                </div>
              ))}
            </div>
          )}
        </CardContent>
      </Card>

      {/* Quick Actions */}
      <div className="grid gap-4 md:grid-cols-2">
        <Card className="cursor-pointer hover:border-primary transition-colors" onClick={() => router.push('/dashboard/deals/upload')}>
          <CardContent className="pt-6">
            <div className="flex items-center gap-4">
              <div className="p-3 rounded-full bg-primary/10">
                <IconUpload className="h-6 w-6 text-primary" />
              </div>
              <div>
                <h3 className="font-semibold">Upload New Document</h3>
                <p className="text-sm text-muted-foreground">
                  Parse LMA-style loan agreements with AI
                </p>
              </div>
            </div>
          </CardContent>
        </Card>

        <Card className="cursor-pointer hover:border-primary transition-colors" onClick={() => router.push('/dashboard/deals')}>
          <CardContent className="pt-6">
            <div className="flex items-center gap-4">
              <div className="p-3 rounded-full bg-primary/10">
                <IconFileText className="h-6 w-6 text-primary" />
              </div>
              <div>
                <h3 className="font-semibold">View All Deals</h3>
                <p className="text-sm text-muted-foreground">
                  Manage deals, covenants, and exports
                </p>
              </div>
            </div>
          </CardContent>
        </Card>
      </div>
    </div>
  );
}
