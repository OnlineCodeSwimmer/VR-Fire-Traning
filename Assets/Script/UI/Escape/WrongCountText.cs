using System.Collections;
using System.Collections.Generic;
using TMPro;
using UnityEngine;

public class WrongCountText : MonoBehaviour
{
    private void OnEnable()
    {
        int count = GameManager.instance.wrongCount; 

        GetComponent<TMP_Text>().text = string.Format("You misidentified {0} item(s) while checking contraband", count);
    }
}
