import { useState, useEffect } from 'react';
import ChatPanel from './components/ChatPanel';
import LivePreview from './components/LivePreview';
import { Product } from './types/product';
import { getProducts } from './services/api';

function App() {
  const [products, setProducts] = useState<Product[]>([]);

  // Initial load if backend has state (unlikely for new session but good for dev refresh)
  useEffect(() => {
    getProducts().then(setProducts).catch(() => {});
  }, []);

  const handleProductUpdate = (updated: Product) => {
      setProducts(prev => prev.map(p => p.id === updated.id ? updated : p));
  };

  return (
    <div className="flex h-screen w-screen overflow-hidden bg-gray-100">
       <div className="w-1/3 min-w-[350px] max-w-[500px]">
          <ChatPanel 
             products={products}
             onProductsLoaded={setProducts} 
             onProductUpdate={handleProductUpdate} 
          />
       </div>
       <div className="flex-1">
          <LivePreview products={products} onUpdateProduct={handleProductUpdate} />
       </div>
    </div>
  );
}

export default App;
