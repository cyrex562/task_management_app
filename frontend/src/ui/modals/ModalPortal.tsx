import React, { useEffect } from 'react';
import ReactDOM from 'react-dom';

const modalRootId = 'modal-root';

export default function ModalPortal({ children }: { children: React.ReactNode }) {
  const el = document.createElement('div');
  useEffect(() => {
    let root = document.getElementById(modalRootId);
    if (!root) {
      root = document.createElement('div');
      root.id = modalRootId;
      document.body.appendChild(root);
    }
    root.appendChild(el);
    return () => { root!.removeChild(el); };
  }, [el]);
  return ReactDOM.createPortal(children, el);
}
