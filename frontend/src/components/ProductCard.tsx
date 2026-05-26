import React from 'react';
import { Product } from '../types/product';
import { AlertCircle, CheckCircle, Image as ImageIcon, Sparkles } from 'lucide-react';
import { generateImage } from '../services/api';

interface Props {
  product: Product;
  onUpdate: (p: Product) => void; 
}

const ProductCard: React.FC<Props> = ({ product, onUpdate }) => {
  
  const handleGenImage = async () => {
    try {
        const updatedProduct = await generateImage(product.id);
        onUpdate(updatedProduct);
    } catch (e) {
        console.error(e);
    }
  };

  return (
    <div className={`border rounded-lg p-4 bg-white shadow-sm transition-all duration-300 ${product.status === 'ready' ? 'border-green-500 ring-1 ring-green-100' : 'border-yellow-400'}`}>
      <div className="flex gap-4">
        <div className="w-24 h-24 bg-gray-100 rounded-md flex-shrink-0 overflow-hidden relative group">
          {product.image_url ? (
            <img src={product.image_url} alt={product.title} className="w-full h-full object-cover" />
          ) : (
            <div className="w-full h-full flex flex-col items-center justify-center text-gray-400 cursor-pointer hover:bg-gray-200" onClick={handleGenImage}>
               <ImageIcon size={24} />
               <span className="text-xs text-center mt-1">No Image</span>
               <div className="absolute inset-0 bg-black/50 opacity-0 group-hover:opacity-100 flex items-center justify-center text-white text-xs transition-opacity">
                 <Sparkles size={14} className="mr-1" /> Generate
               </div>
            </div>
          )}
        </div>
        
        <div className="flex-1 min-w-0">
          <div className="flex justify-between items-start">
             <h3 className="font-semibold text-gray-800 truncate">{product.title}</h3>
             {product.status === 'ready' ? (
                 <span className="inline-flex items-center px-2 py-0.5 rounded text-xs font-medium bg-green-100 text-green-800">
                     <CheckCircle size={12} className="mr-1" /> Ready
                 </span>
             ) : (
                 <span className="inline-flex items-center px-2 py-0.5 rounded text-xs font-medium bg-yellow-100 text-yellow-800">
                     <AlertCircle size={12} className="mr-1" /> Incomplete
                 </span>
             )}
          </div>
          
          <p className="text-sm text-gray-500 mt-1 line-clamp-2">{product.description || 'No description available.'}</p>
          
          <div className="mt-2 text-sm text-gray-600 grid grid-cols-2 gap-x-4 gap-y-1">
             <div className="truncate">Brand: <span className={!product.brand ? "text-red-400" : ""}>{product.brand || '---'}</span></div>
             <div className="truncate">SKU: <span className={!product.sku ? "text-red-400" : ""}>{product.sku || '---'}</span></div>
             <div className="truncate">Price: <span className={!product.original_price ? "text-red-400" : ""}>{product.original_price || '---'}</span></div>
             <div className="truncate">Stock: <span className={product.stock_quantity === null ? "text-red-400" : ""}>{product.stock_quantity ?? '---'}</span></div>
             
             {/* Render Specifications */}
             {Object.entries(product.specifications).map(([key, val]) => (
                <div key={key} className="truncate col-span-2 sm:col-span-1">
                    <span className="font-medium text-gray-500">{key}:</span> {String(val)}
                </div>
             ))}
          </div>

          {!product.image_url && (
              <button onClick={handleGenImage} className="mt-2 text-xs text-indigo-600 hover:text-indigo-800 flex items-center">
                  <Sparkles size={12} className="mr-1"/> AI Generate Image
              </button>
          )}

          {product.missing_fields.length > 0 && (
              <div className="mt-2">
                  <p className="text-xs text-red-500 font-medium">Missing: {product.missing_fields.join(', ')}</p>
              </div>
          )}
        </div>
      </div>
    </div>
  );
};

export default ProductCard;
