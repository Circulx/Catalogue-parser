import React from 'react';
import { Product } from '../types/product';
import ProductCard from './ProductCard';

interface Props {
  products: Product[];
  onUpdateProduct: (p: Product) => void;
}

const LivePreview: React.FC<Props> = ({ products, onUpdateProduct }) => {
  return (
    <div className="h-full overflow-y-auto p-6 bg-gray-50">
      <h2 className="text-xl font-bold text-gray-800 mb-4 flex items-center">
        Live Preview <span className="ml-2 text-sm font-normal text-gray-500">({products.length} Items)</span>
      </h2>
      <div className="grid grid-cols-1 gap-4">
         {products.map(p => (
             <ProductCard key={p.id} product={p} onUpdate={onUpdateProduct} />
         ))}
         {products.length === 0 && (
             <div className="text-center text-gray-400 mt-20">
                 <p>No products yet.</p>
                 <p className="text-sm">Upload a catalogue to begin.</p>
             </div>
         )}
      </div>
    </div>
  );
};

export default LivePreview;
