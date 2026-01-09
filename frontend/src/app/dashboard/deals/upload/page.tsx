import { DealUpload } from '@/features/deals/components/deal-upload';

export const metadata = {
    title: 'Upload Document | Doc2Deal'
};

export default function UploadPage() {
    return (
        <div className="container mx-auto py-6">
            <DealUpload />
        </div>
    );
}
