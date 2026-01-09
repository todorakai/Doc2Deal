'use client';

import { useCallback, useState } from 'react';
import { useDropzone } from 'react-dropzone';
import { useRouter } from 'next/navigation';
import { IconUpload, IconFile, IconX, IconLoader2 } from '@tabler/icons-react';
import { toast } from 'sonner';
import { Button } from '@/components/ui/button';
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/components/ui/card';
import { Progress } from '@/components/ui/progress';
import { cn } from '@/lib/utils';
import api, { ApiError } from '@/lib/api';

interface DealUploadProps {
    onUploadComplete?: (dealId: string) => void;
}

export function DealUpload({ onUploadComplete }: DealUploadProps) {
    const router = useRouter();
    const [file, setFile] = useState<File | null>(null);
    const [uploading, setUploading] = useState(false);
    const [progress, setProgress] = useState(0);
    const [status, setStatus] = useState<string>('');

    const onDrop = useCallback((acceptedFiles: File[]) => {
        const selectedFile = acceptedFiles[0];
        if (selectedFile) {
            const fileName = selectedFile.name.toLowerCase();
            if (!fileName.endsWith('.pdf') && !fileName.endsWith('.txt')) {
                toast.error('Please upload a PDF or TXT file');
                return;
            }
            if (selectedFile.size > 50 * 1024 * 1024) {
                toast.error('File size must be less than 50MB');
                return;
            }
            setFile(selectedFile);
        }
    }, []);

    const { getRootProps, getInputProps, isDragActive } = useDropzone({
        onDrop,
        accept: {
            'application/pdf': ['.pdf'],
            'text/plain': ['.txt']
        },
        maxFiles: 1,
        maxSize: 50 * 1024 * 1024
    });

    const handleUpload = async () => {
        if (!file) return;

        setUploading(true);
        setProgress(10);
        setStatus('Uploading document...');

        try {
            setProgress(30);
            setStatus('Parsing PDF...');

            const deal = await api.uploadDocument(file);

            setProgress(70);
            setStatus('Extracting deal data...');

            await new Promise((resolve) => setTimeout(resolve, 500));

            setProgress(100);
            setStatus('Complete!');

            toast.success('Document processed successfully', {
                description: `Extracted deal for ${deal.borrower_name}`
            });

            if (onUploadComplete) {
                onUploadComplete(deal.id);
            } else {
                router.push(`/dashboard/deals/${deal.id}`);
            }
        } catch (error) {
            if (error instanceof ApiError) {
                toast.error('Upload failed', { description: error.detail });
            } else {
                toast.error('Upload failed', { description: 'An unexpected error occurred' });
            }
            setProgress(0);
            setStatus('');
        } finally {
            setUploading(false);
        }
    };

    const removeFile = () => {
        setFile(null);
        setProgress(0);
        setStatus('');
    };

    return (
        <Card className="w-full max-w-2xl mx-auto">
            <CardHeader>
                <CardTitle>Upload Loan Document</CardTitle>
                <CardDescription>
                    Upload an LMA-style loan agreement PDF to extract deal data, covenants, and reporting requirements.
                </CardDescription>
            </CardHeader>
            <CardContent className="space-y-4">
                {!file ? (
                    <div
                        {...getRootProps()}
                        className={cn(
                            'border-2 border-dashed rounded-lg p-8 text-center cursor-pointer transition-colors',
                            isDragActive
                                ? 'border-primary bg-primary/5'
                                : 'border-muted-foreground/25 hover:border-primary/50'
                        )}
                    >
                        <input {...getInputProps()} />
                        <IconUpload className="mx-auto h-12 w-12 text-muted-foreground mb-4" />
                        <p className="text-lg font-medium">
                            {isDragActive ? 'Drop the file here' : 'Drag & drop a PDF or TXT file here'}
                        </p>
                        <p className="text-sm text-muted-foreground mt-1">
                            or click to select a file (max 50MB)
                        </p>
                    </div>
                ) : (
                    <div className="space-y-4">
                        <div className="flex items-center gap-3 p-4 bg-muted rounded-lg">
                            <IconFile className="h-8 w-8 text-primary" />
                            <div className="flex-1 min-w-0">
                                <p className="font-medium truncate">{file.name}</p>
                                <p className="text-sm text-muted-foreground">
                                    {(file.size / (1024 * 1024)).toFixed(2)} MB
                                </p>
                            </div>
                            {!uploading && (
                                <Button variant="ghost" size="icon" onClick={removeFile}>
                                    <IconX className="h-4 w-4" />
                                </Button>
                            )}
                        </div>

                        {uploading && (
                            <div className="space-y-2">
                                <Progress value={progress} className="h-2" />
                                <p className="text-sm text-muted-foreground text-center">{status}</p>
                            </div>
                        )}

                        <Button
                            onClick={handleUpload}
                            disabled={uploading}
                            className="w-full"
                            size="lg"
                        >
                            {uploading ? (
                                <>
                                    <IconLoader2 className="mr-2 h-4 w-4 animate-spin" />
                                    Processing...
                                </>
                            ) : (
                                <>
                                    <IconUpload className="mr-2 h-4 w-4" />
                                    Process Document
                                </>
                            )}
                        </Button>
                    </div>
                )}
            </CardContent>
        </Card>
    );
}
