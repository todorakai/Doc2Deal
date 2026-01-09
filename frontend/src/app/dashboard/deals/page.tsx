import { DealList } from '@/features/deals/components/deal-list';

export const metadata = {
    title: 'Deals | Doc2Deal'
};

export default function DealsPage() {
    return (
        <div className="container mx-auto py-6">
            <DealList />
        </div>
    );
}
