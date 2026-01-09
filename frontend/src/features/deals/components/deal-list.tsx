'use client';

import { useEffect, useState } from 'react';
import { useRouter } from 'next/navigation';
import { IconSearch, IconTrash, IconEye, IconPlus, IconLoader2 } from '@tabler/icons-react';
import { toast } from 'sonner';
import { Button } from '@/components/ui/button';
import { Input } from '@/components/ui/input';
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/components/ui/card';
import {
    Table,
    TableBody,
    TableCell,
    TableHead,
    TableHeader,
    TableRow
} from '@/components/ui/table';
import {
    AlertDialog,
    AlertDialogAction,
    AlertDialogCancel,
    AlertDialogContent,
    AlertDialogDescription,
    AlertDialogFooter,
    AlertDialogHeader,
    AlertDialogTitle,
    AlertDialogTrigger
} from '@/components/ui/alert-dialog';
import { Badge } from '@/components/ui/badge';
import { Skeleton } from '@/components/ui/skeleton';
import api, { ApiError } from '@/lib/api';
import type { DealSummary } from '@/types/deal';
import { formatDistanceToNow } from 'date-fns';

export function DealList() {
    const router = useRouter();
    const [deals, setDeals] = useState<DealSummary[]>([]);
    const [loading, setLoading] = useState(true);
    const [search, setSearch] = useState('');
    const [deleting, setDeleting] = useState<string | null>(null);

    const fetchDeals = async (searchQuery?: string) => {
        try {
            setLoading(true);
            const data = await api.listDeals(searchQuery);
            setDeals(data);
        } catch (error) {
            if (error instanceof ApiError) {
                toast.error('Failed to load deals', { description: error.detail });
            }
        } finally {
            setLoading(false);
        }
    };

    useEffect(() => {
        fetchDeals();
    }, []);

    useEffect(() => {
        const timer = setTimeout(() => {
            fetchDeals(search || undefined);
        }, 300);
        return () => clearTimeout(timer);
    }, [search]);

    const handleDelete = async (dealId: string) => {
        try {
            setDeleting(dealId);
            await api.deleteDeal(dealId);
            setDeals((prev) => prev.filter((d) => d.id !== dealId));
            toast.success('Deal deleted successfully');
        } catch (error) {
            if (error instanceof ApiError) {
                toast.error('Failed to delete deal', { description: error.detail });
            }
        } finally {
            setDeleting(null);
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
                <div className="flex items-center justify-between">
                    <div>
                        <CardTitle>Deals</CardTitle>
                        <CardDescription>Manage your loan agreements and extracted deal data</CardDescription>
                    </div>
                    <Button onClick={() => router.push('/dashboard/deals/upload')}>
                        <IconPlus className="mr-2 h-4 w-4" />
                        Upload Document
                    </Button>
                </div>
            </CardHeader>
            <CardContent>
                <div className="mb-4">
                    <div className="relative">
                        <IconSearch className="absolute left-3 top-1/2 -translate-y-1/2 h-4 w-4 text-muted-foreground" />
                        <Input
                            placeholder="Search by borrower or facility type..."
                            value={search}
                            onChange={(e) => setSearch(e.target.value)}
                            className="pl-9"
                        />
                    </div>
                </div>

                {loading ? (
                    <div className="space-y-3">
                        {[...Array(5)].map((_, i) => (
                            <Skeleton key={i} className="h-16 w-full" />
                        ))}
                    </div>
                ) : deals.length === 0 ? (
                    <div className="text-center py-12">
                        <p className="text-muted-foreground">
                            {search ? 'No deals found matching your search' : 'No deals yet. Upload a document to get started.'}
                        </p>
                    </div>
                ) : (
                    <Table>
                        <TableHeader>
                            <TableRow>
                                <TableHead>Borrower</TableHead>
                                <TableHead>Facility Type</TableHead>
                                <TableHead className="text-right">Amount</TableHead>
                                <TableHead>Status</TableHead>
                                <TableHead>Created</TableHead>
                                <TableHead className="text-right">Actions</TableHead>
                            </TableRow>
                        </TableHeader>
                        <TableBody>
                            {deals.map((deal) => (
                                <TableRow
                                    key={deal.id}
                                    className="cursor-pointer"
                                    onClick={() => router.push(`/dashboard/deals/${deal.id}`)}
                                >
                                    <TableCell className="font-medium">{deal.borrower_name}</TableCell>
                                    <TableCell>{deal.facility_type || 'N/A'}</TableCell>
                                    <TableCell className="text-right font-mono">
                                        {formatAmount(deal.loan_amount, deal.currency)}
                                    </TableCell>
                                    <TableCell>
                                        <Badge variant={deal.status === 'active' ? 'default' : 'secondary'}>
                                            {deal.status}
                                        </Badge>
                                    </TableCell>
                                    <TableCell className="text-muted-foreground">
                                        {formatDistanceToNow(new Date(deal.created_at), { addSuffix: true })}
                                    </TableCell>
                                    <TableCell className="text-right">
                                        <div className="flex items-center justify-end gap-2" onClick={(e) => e.stopPropagation()}>
                                            <Button
                                                variant="ghost"
                                                size="icon"
                                                onClick={() => router.push(`/dashboard/deals/${deal.id}`)}
                                            >
                                                <IconEye className="h-4 w-4" />
                                            </Button>
                                            <AlertDialog>
                                                <AlertDialogTrigger asChild>
                                                    <Button variant="ghost" size="icon">
                                                        <IconTrash className="h-4 w-4 text-destructive" />
                                                    </Button>
                                                </AlertDialogTrigger>
                                                <AlertDialogContent>
                                                    <AlertDialogHeader>
                                                        <AlertDialogTitle>Delete Deal</AlertDialogTitle>
                                                        <AlertDialogDescription>
                                                            Are you sure you want to delete the deal for {deal.borrower_name}? This action cannot be undone.
                                                        </AlertDialogDescription>
                                                    </AlertDialogHeader>
                                                    <AlertDialogFooter>
                                                        <AlertDialogCancel>Cancel</AlertDialogCancel>
                                                        <AlertDialogAction
                                                            onClick={() => handleDelete(deal.id)}
                                                            className="bg-destructive text-destructive-foreground hover:bg-destructive/90"
                                                        >
                                                            {deleting === deal.id ? (
                                                                <IconLoader2 className="h-4 w-4 animate-spin" />
                                                            ) : (
                                                                'Delete'
                                                            )}
                                                        </AlertDialogAction>
                                                    </AlertDialogFooter>
                                                </AlertDialogContent>
                                            </AlertDialog>
                                        </div>
                                    </TableCell>
                                </TableRow>
                            ))}
                        </TableBody>
                    </Table>
                )}
            </CardContent>
        </Card>
    );
}
