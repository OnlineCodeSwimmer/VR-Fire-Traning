using System.Collections;
using System.Collections.Generic;
using UnityEngine;

public class SmokeBendDetection : MonoBehaviour
{
    private void OnTriggerStay(Collider other)
    {
        if (!other.CompareTag("Player")) return; 
        GameManager.instance.CountStandingInSmoke(); 
    }
}
