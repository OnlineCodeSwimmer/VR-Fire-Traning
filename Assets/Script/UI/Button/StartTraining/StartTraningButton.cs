using System.Collections;
using System.Collections.Generic;
using UnityEngine;


    public class StartTrainingButton : MonoBehaviour
    {
        public GameObject mainMenuPanel; 
        public GameObject modeSelectionPanel; 

        public void ShowModeSelection() 
        {
        mainMenuPanel.SetActive(false);
        modeSelectionPanel.SetActive(true);
        }
    }

