export const MODELS={
 "mercedes-amg-g63":{"name":"Mercedes-AMG G 63 (2025)","note":"G 63 đen than: hốc gió sâu với ba nan đứng mỗi bên, sơn kim loại và kính ám khói.","angle":[5.8,2.75,7.2],"sideAngle":[0,0.19,8],"mod":"mercedes-amg-g63","category":"phuong-tien","assetVersion":"g63-2025-2"},
};
export async function makeModel(T,id,options){ if(!Object.hasOwn(MODELS,id))throw new RangeError(id); return (await import("../do-bep-rieng-360/mercedes-amg-g63.mjs?v=g63-2025-2")).build(T,id,options); }
