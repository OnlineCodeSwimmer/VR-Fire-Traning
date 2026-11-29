using System.Collections;
using System.Collections.Generic;
using Unity.XR.CoreUtils;
using UnityEngine;

public class EscapeUI : MonoBehaviour
{
    //Result UI
    [Header("Result UI")]
    public GameObject resultUI;
    public GameObject imperfectUI;

    //Air Wall
    [Header("Air Wall")]
    public GameObject[] airWalls;

    //Checking Condition
    [Header("Checking Condition")]
    public bool checkEscapeConditions;

    //Guide UI
    [SerializeField] private GameObject[] guidesToHide;
    private void OnTriggerEnter(Collider other)
    {
        if (!other.CompareTag("Player")) return;

        foreach (GameObject guide in guidesToHide)
        {
            guide.SetActive(false);
        }

        if (!checkEscapeConditions || !imperfectUI.GetComponent<ImperfectResultUI>().ShowIfNeeded())
        {
            resultUI.SetActive(true); 
        }


        foreach(GameObject airWall in airWalls)
        {
            airWall.SetActive(true);
        }
        GetComponent<BoxCollider>().enabled = false; 
    }
}
