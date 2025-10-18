import React, { useState } from "react";
import { LiveProvider, LiveError, LivePreview } from "react-live";


export default function DynamicComponentRenderer({ code, dataModel }) {

  

  return (
    <LiveProvider code={code} scope={{ React, data: dataModel }}>
      <div className="w-full h-full overflow-auto bg-white rounded-lg">
        <LivePreview className="p-6" />
      </div>
      <LiveError className="bg-red-100 text-red-600 p-3 mt-4 rounded" />
    </LiveProvider>
  );n
}
