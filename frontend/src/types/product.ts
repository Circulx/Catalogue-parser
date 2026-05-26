export interface Product {
    id: number;
    title: string;
    category?: string | null;
    brand?: string | null;
    sku?: string | null;
    description?: string | null;
    original_price?: number | null;
    discounted_price?: number | null;
    stock_quantity?: number | null;
    specifications: Record<string, string>;
    image_url?: string | null;
    missing_fields: string[];
    status: 'incomplete' | 'ready';
}

export interface ChatReference {
    message: string;
    product_id?: number;
}
