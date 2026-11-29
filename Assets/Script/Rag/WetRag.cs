using System.Collections;
using System.Collections.Generic;
using UnityEngine;

public class WetRag : MonoBehaviour
{
    //Material
    [Header("Material")]
    public Material dryMaterial;
    public Material wetMaterial;



    private void OnTriggerEnter(Collider other)
    {
        if (!other.TryGetComponent(out MeshRenderer rag) || rag.sharedMaterial != dryMaterial) return; 
        rag.sharedMaterial = wetMaterial; 
    }
}
